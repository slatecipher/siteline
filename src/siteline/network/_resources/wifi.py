"""WiFi networks (SSIDs), under `/sites/{site_id}/wifi/broadcasts`."""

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
    IotOptimizedWifiBroadcastCreateUpdate,
    Page,
    StandardWifiBroadcastCreateUpdate,
    WifiBroadcastDetails,
    WifiBroadcastOverview,
)

# A plain union: see `NetworkBody` in networks.py.
type WifiBody = StandardWifiBroadcastCreateUpdate | IotOptimizedWifiBroadcastCreateUpdate


# How `edit` turns changes into a body: see `siteline.network._edit`.
EDIT_WIFI = Edit(WifiBroadcastDetails, WifiBody)


class Wifi(Resource, prefix="/sites/{site_id}/wifi/broadcasts", tags=["wifi"]):
    """The site's WiFi networks (SSIDs), which the API calls WiFi broadcasts."""

    @method.get("/{wifi_id}")
    def get(self, site_id: UUID, wifi_id: UUID) -> WifiBroadcastDetails:
        """Fetch one WiFi network's settings: security, bands, network, filters.

        Its passphrase is hidden in the result (`**********`): it's a secret
        the console returns in full, which a person can read in Python with
        `.get_secret_value()`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, wifi: Annotated[WifiBody, Json()]) -> WifiBroadcastDetails:
        """Create a WiFi network (SSID) on the site's access points.

        Its `type` is `STANDARD`, or `IOT_OPTIMIZED` for a 2.4 GHz network
        tuned for smart-home devices.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi: The WiFi network's settings.
        """
        ...

    @method.put("/{wifi_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(self, site_id: UUID, wifi_id: UUID, wifi: Annotated[WifiBody, Json()]) -> WifiBroadcastDetails:
        """Replace a WiFi network's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Its clients reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
            wifi: The WiFi network's settings, all of them.
        """
        ...

    @method.get("/{wifi_id}")
    def _get_raw(self, site_id: UUID, wifi_id: UUID) -> dict[str, Any]: ...

    @method.put("/{wifi_id}")
    def _put_raw(
        self, site_id: UUID, wifi_id: UUID, body: Annotated[dict[str, Any], Json()]
    ) -> WifiBroadcastDetails: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, wifi_id: UUID, changes: dict[str, Any]) -> WifiBroadcastDetails:
        """Change some of a WiFi network's settings, keeping the rest.

        It fetches the WiFi network's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. Its passphrase stays unless you
        give a new one: the details show it masked, and the mask isn't
        accepted. Its clients reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
            changes: The settings to change, by the names its details have, such
                as `{"hide_name": true}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, wifi_id)
        return self._put_raw(site_id, wifi_id, EDIT_WIFI(raw, changes))

    @method.delete("/{wifi_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, wifi_id: UUID, force: Annotated[bool | None, Query()] = None) -> None:
        """Delete a WiFi network: its clients are disconnected.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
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
    ) -> Iterator[WifiBroadcastOverview]:
        """Yield every WiFi network of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `enabled.eq(true)`.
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
    ) -> Page[WifiBroadcastOverview]:
        """List the site's WiFi networks (SSIDs), a page at a time.

        Each has its ID, name, whether it's enabled, its bands, its network
        and its security type.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `enabled`,
                `name`, `broadcastingFrequenciesGHz`, `metadata.origin`,
                `network.type`, `network.networkId`,
                `securityConfiguration.type`, `broadcastingDeviceFilter.type`,
                `broadcastingDeviceFilter.deviceIds`,
                `broadcastingDeviceFilter.deviceTagIds` or
                `hotspotConfiguration.type`, such as
                `securityConfiguration.type.eq('WPA2_PERSONAL')`.
        """
        ...


class AsyncWifi(AsyncResource, prefix="/sites/{site_id}/wifi/broadcasts", tags=["wifi"]):
    """The site's WiFi networks (SSIDs), which the API calls WiFi broadcasts."""

    @method.get("/{wifi_id}")
    async def get(self, site_id: UUID, wifi_id: UUID) -> WifiBroadcastDetails:
        """Fetch one WiFi network's settings: security, bands, network, filters.

        Its passphrase is hidden in the result (`**********`): it's a secret
        the console returns in full, which a person can read in Python with
        `.get_secret_value()`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, wifi: Annotated[WifiBody, Json()]) -> WifiBroadcastDetails:
        """Create a WiFi network (SSID) on the site's access points.

        Its `type` is `STANDARD`, or `IOT_OPTIMIZED` for a 2.4 GHz network
        tuned for smart-home devices.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi: The WiFi network's settings.
        """
        ...

    @method.put("/{wifi_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(self, site_id: UUID, wifi_id: UUID, wifi: Annotated[WifiBody, Json()]) -> WifiBroadcastDetails:
        """Replace a WiFi network's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Its clients reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
            wifi: The WiFi network's settings, all of them.
        """
        ...

    @method.get("/{wifi_id}")
    async def _get_raw(self, site_id: UUID, wifi_id: UUID) -> dict[str, Any]: ...

    @method.put("/{wifi_id}")
    async def _put_raw(
        self, site_id: UUID, wifi_id: UUID, body: Annotated[dict[str, Any], Json()]
    ) -> WifiBroadcastDetails: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, wifi_id: UUID, changes: dict[str, Any]) -> WifiBroadcastDetails:
        """Change some of a WiFi network's settings, keeping the rest.

        It fetches the WiFi network's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. Its passphrase stays unless you
        give a new one: the details show it masked, and the mask isn't
        accepted. Its clients reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
            changes: The settings to change, by the names its details have, such
                as `{"hide_name": true}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, wifi_id)
        return await self._put_raw(site_id, wifi_id, EDIT_WIFI(raw, changes))

    @method.delete("/{wifi_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, wifi_id: UUID, force: Annotated[bool | None, Query()] = None) -> None:
        """Delete a WiFi network: its clients are disconnected.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            wifi_id: The WiFi network's ID, from the WiFi network list.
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
    ) -> AsyncIterator[WifiBroadcastOverview]:
        """Yield every WiFi network of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `enabled.eq(true)`.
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
    ) -> Page[WifiBroadcastOverview]:
        """List the site's WiFi networks (SSIDs), a page at a time.

        Each has its ID, name, whether it's enabled, its bands, its network
        and its security type.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `enabled`,
                `name`, `broadcastingFrequenciesGHz`, `metadata.origin`,
                `network.type`, `network.networkId`,
                `securityConfiguration.type`, `broadcastingDeviceFilter.type`,
                `broadcastingDeviceFilter.deviceIds`,
                `broadcastingDeviceFilter.deviceTagIds` or
                `hotspotConfiguration.type`, such as
                `securityConfiguration.type.eq('WPA2_PERSONAL')`.
        """
        ...
