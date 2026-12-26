"""Firewall zones and policies, under `/sites/{site_id}/firewall`."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Any
from uuid import UUID

from clientx import AsyncResource, Json, Query, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import tool

from siteline._constants import ADDS, CHANGES
from siteline.network._edit import Edit
from siteline.network._resources._common import SEND_GIVEN, SEND_SET, Filter, Limit, Offset, PageSize
from siteline.network.models import (
    FirewallPolicy,
    FirewallPolicyCreateUpdate,
    FirewallPolicyOrdering,
    FirewallZone,
    FirewallZoneCreateUpdate,
    Page,
)

type _SourceZone = Annotated[UUID, Query(alias="sourceFirewallZoneId")]
type _DestinationZone = Annotated[UUID, Query(alias="destinationFirewallZoneId")]


# How `edit` turns changes into a body: see `siteline.network._edit`.
EDIT_ZONE = Edit(FirewallZone, FirewallZoneCreateUpdate)
EDIT_POLICY = Edit(FirewallPolicy, FirewallPolicyCreateUpdate)


class FirewallZones(Resource, prefix="/sites/{site_id}/firewall/zones", tags=["firewall"]):
    """The site's firewall zones: groups of networks policies apply to."""

    @method.get("/{zone_id}")
    def get(self, site_id: UUID, zone_id: UUID) -> FirewallZone:
        """Fetch one firewall zone: its name and networks.

        The networks are IDs: `networks_get` has each one's name. Use it with a
        `zone_id` from a network or policy; `firewall_zones_list` returns the
        same for every zone. For what passes between zones, use
        `firewall_policies_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The zone's ID, from the zone list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, zone: Annotated[FirewallZoneCreateUpdate, Json()]) -> FirewallZone:
        """Create a custom firewall zone of networks.

        A network belongs to one zone: adding it here moves it from its zone,
        and the policies of its old zone stop applying to it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone: The zone's name and network IDs.
        """
        ...

    @method.put("/{zone_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(self, site_id: UUID, zone_id: UUID, zone: Annotated[FirewallZoneCreateUpdate, Json()]) -> FirewallZone:
        """Replace a firewall zone's name and networks with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The zone's ID, from the zone list.
            zone: The zone's name and network IDs, all of them.
        """
        ...

    @method.get("/{zone_id}")
    def _get_raw(self, site_id: UUID, zone_id: UUID) -> dict[str, Any]: ...

    @method.put("/{zone_id}")
    def _put_raw(self, site_id: UUID, zone_id: UUID, body: Annotated[dict[str, Any], Json()]) -> FirewallZone: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, zone_id: UUID, changes: dict[str, Any]) -> FirewallZone:
        """Change some of a firewall zone's settings, keeping the rest.

        It fetches the firewall zone's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The firewall zone's ID, from the zone list.
            changes: The settings to change, by the names its details have, such
                as `{"network_ids": [...]}` (the whole list). A nested object is
                merged into the current one, unless its `type` (or other kind)
                changes; a list replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, zone_id)
        return self._put_raw(site_id, zone_id, EDIT_ZONE(raw, changes))

    @method.delete("/{zone_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, zone_id: UUID) -> None:
        """Delete a custom firewall zone, and its policies.

        Predefined zones (Internal, External, Gateway, VPN, Hotspot, DMZ)
        can't be deleted.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The zone's ID, from the zone list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[FirewallZone]:
        """Yield every firewall zone of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Internal')`.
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
    ) -> Page[FirewallZone]:
        """List the site's firewall zones, a page at a time.

        The predefined zones are Internal, External, Gateway, VPN, Hotspot
        and DMZ; others are custom. Policies apply from one zone to another.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`,
                `metadata.origin` or `metadata.configurable`, such as
                `metadata.origin.eq('USER_DEFINED')`.
        """
        ...


class FirewallPolicies(Resource, prefix="/sites/{site_id}/firewall/policies", tags=["firewall"]):
    """The site's firewall policies: what traffic may pass from zone to zone."""

    @method.get("/ordering")
    def get_order(
        self, site_id: UUID, source_zone_id: _SourceZone, destination_zone_id: _DestinationZone
    ) -> FirewallPolicyOrdering:
        """Fetch the order of the user-defined policies between two zones.

        The first that matches a packet decides. Policies of yours come in
        two lists: before the predefined ones, and after.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            source_zone_id: The zone traffic comes from.
            destination_zone_id: The zone traffic goes to.
        """
        ...

    @method.put("/ordering", tool_options=CHANGES, dump_options=SEND_SET)
    def set_order(
        self,
        site_id: UUID,
        source_zone_id: _SourceZone,
        destination_zone_id: _DestinationZone,
        order: Annotated[FirewallPolicyOrdering, Json()],
    ) -> FirewallPolicyOrdering:
        """Reorder the user-defined policies from one zone to another.

        The first policy that matches a packet decides, so order changes what
        passes. List every user-defined policy of the zone pair, in the new
        order, in `before_system_defined` or `after_system_defined` of
        `ordered_firewall_policy_ids`: start from the current order.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            source_zone_id: The zone traffic comes from.
            destination_zone_id: The zone traffic goes to.
            order: The new order, of every user-defined policy of the pair.
        """
        ...

    @method.get("/{policy_id}")
    def get(self, site_id: UUID, policy_id: UUID) -> FirewallPolicy:
        """Fetch one firewall policy: its zones, action, matching and schedule.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, policy: Annotated[FirewallPolicyCreateUpdate, Json()]) -> FirewallPolicy:
        """Create a firewall policy between two zones.

        It takes effect right away, at the end of the zone pair's user
        policies: change the order to move it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy: The policy's settings.
        """
        ...

    @method.put("/{policy_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(
        self, site_id: UUID, policy_id: UUID, policy: Annotated[FirewallPolicyCreateUpdate, Json()]
    ) -> FirewallPolicy:
        """Replace a firewall policy's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
            policy: The policy's settings, all of them.
        """
        ...

    @method.get("/{policy_id}")
    def _get_raw(self, site_id: UUID, policy_id: UUID) -> dict[str, Any]: ...

    @method.put("/{policy_id}")
    def _put_raw(self, site_id: UUID, policy_id: UUID, body: Annotated[dict[str, Any], Json()]) -> FirewallPolicy: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, policy_id: UUID, changes: dict[str, Any]) -> FirewallPolicy:
        """Change some of a firewall policy's settings, keeping the rest.

        It fetches the firewall policy's current settings, applies only
        `changes`, checks the result, and saves it, so the settings not named
        stay, including any siteline doesn't know. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The firewall policy's ID, from the policy list.
            changes: The settings to change, by the names its details have, such
                as `{"enabled": false}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, policy_id)
        return self._put_raw(site_id, policy_id, EDIT_POLICY(raw, changes))

    @method.patch("/{policy_id}", tool_options=CHANGES, dump_options=SEND_GIVEN)
    def set_logging(
        self,
        site_id: UUID,
        policy_id: UUID,
        logging_enabled: Annotated[bool | None, Json(alias="loggingEnabled")] = None,
        report_flow_enabled: Annotated[bool | None, Json(alias="reportFlowEnabled")] = None,
    ) -> FirewallPolicy:
        """Turn a firewall policy's logging on or off, even a predefined one's.

        Turning it off hides the traffic it matches from the admin's logs and
        Insights. What the policy allows or blocks doesn't change.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
            logging_enabled: Whether matched traffic goes to the syslog.
            report_flow_enabled: Whether matched traffic shows in Insights
                Flows.
        """
        ...

    @method.delete("/{policy_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, policy_id: UUID) -> None:
        """Delete a user-defined firewall policy; it stops applying right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[FirewallPolicy]:
        """Yield every firewall policy of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as
                `metadata.origin.eq('USER_DEFINED')`.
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
    ) -> Page[FirewallPolicy]:
        """List the site's firewall policies, a page at a time.

        Each has its source and destination zone, action (`ALLOW`, `BLOCK` or
        `REJECT`), matching, `index` and whether it's enabled. Predefined
        policies have `metadata.origin` `SYSTEM_DEFINED`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`,
                `source.zoneId`, `destination.zoneId` or `metadata.origin`,
                such as `metadata.origin.eq('USER_DEFINED')`.
        """
        ...


class AsyncFirewallZones(AsyncResource, prefix="/sites/{site_id}/firewall/zones", tags=["firewall"]):
    """The site's firewall zones: groups of networks policies apply to."""

    @method.get("/{zone_id}")
    async def get(self, site_id: UUID, zone_id: UUID) -> FirewallZone:
        """Fetch one firewall zone: its name and networks.

        The networks are IDs: `networks_get` has each one's name. Use it with a
        `zone_id` from a network or policy; `firewall_zones_list` returns the
        same for every zone. For what passes between zones, use
        `firewall_policies_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The zone's ID, from the zone list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, zone: Annotated[FirewallZoneCreateUpdate, Json()]) -> FirewallZone:
        """Create a custom firewall zone of networks.

        A network belongs to one zone: adding it here moves it from its zone,
        and the policies of its old zone stop applying to it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone: The zone's name and network IDs.
        """
        ...

    @method.put("/{zone_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(
        self, site_id: UUID, zone_id: UUID, zone: Annotated[FirewallZoneCreateUpdate, Json()]
    ) -> FirewallZone:
        """Replace a firewall zone's name and networks with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The zone's ID, from the zone list.
            zone: The zone's name and network IDs, all of them.
        """
        ...

    @method.get("/{zone_id}")
    async def _get_raw(self, site_id: UUID, zone_id: UUID) -> dict[str, Any]: ...

    @method.put("/{zone_id}")
    async def _put_raw(self, site_id: UUID, zone_id: UUID, body: Annotated[dict[str, Any], Json()]) -> FirewallZone: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, zone_id: UUID, changes: dict[str, Any]) -> FirewallZone:
        """Change some of a firewall zone's settings, keeping the rest.

        It fetches the firewall zone's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The firewall zone's ID, from the zone list.
            changes: The settings to change, by the names its details have, such
                as `{"network_ids": [...]}` (the whole list). A nested object is
                merged into the current one, unless its `type` (or other kind)
                changes; a list replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, zone_id)
        return await self._put_raw(site_id, zone_id, EDIT_ZONE(raw, changes))

    @method.delete("/{zone_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, zone_id: UUID) -> None:
        """Delete a custom firewall zone, and its policies.

        Predefined zones (Internal, External, Gateway, VPN, Hotspot, DMZ)
        can't be deleted.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            zone_id: The zone's ID, from the zone list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[FirewallZone]:
        """Yield every firewall zone of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Internal')`.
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
    ) -> Page[FirewallZone]:
        """List the site's firewall zones, a page at a time.

        The predefined zones are Internal, External, Gateway, VPN, Hotspot
        and DMZ; others are custom. Policies apply from one zone to another.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`,
                `metadata.origin` or `metadata.configurable`, such as
                `metadata.origin.eq('USER_DEFINED')`.
        """
        ...


class AsyncFirewallPolicies(AsyncResource, prefix="/sites/{site_id}/firewall/policies", tags=["firewall"]):
    """The site's firewall policies: what traffic may pass from zone to zone."""

    @method.get("/ordering")
    async def get_order(
        self, site_id: UUID, source_zone_id: _SourceZone, destination_zone_id: _DestinationZone
    ) -> FirewallPolicyOrdering:
        """Fetch the order of the user-defined policies between two zones.

        The first that matches a packet decides. Policies of yours come in
        two lists: before the predefined ones, and after.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            source_zone_id: The zone traffic comes from.
            destination_zone_id: The zone traffic goes to.
        """
        ...

    @method.put("/ordering", tool_options=CHANGES, dump_options=SEND_SET)
    async def set_order(
        self,
        site_id: UUID,
        source_zone_id: _SourceZone,
        destination_zone_id: _DestinationZone,
        order: Annotated[FirewallPolicyOrdering, Json()],
    ) -> FirewallPolicyOrdering:
        """Reorder the user-defined policies from one zone to another.

        The first policy that matches a packet decides, so order changes what
        passes. List every user-defined policy of the zone pair, in the new
        order, in `before_system_defined` or `after_system_defined` of
        `ordered_firewall_policy_ids`: start from the current order.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            source_zone_id: The zone traffic comes from.
            destination_zone_id: The zone traffic goes to.
            order: The new order, of every user-defined policy of the pair.
        """
        ...

    @method.get("/{policy_id}")
    async def get(self, site_id: UUID, policy_id: UUID) -> FirewallPolicy:
        """Fetch one firewall policy: its zones, action, matching and schedule.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, policy: Annotated[FirewallPolicyCreateUpdate, Json()]) -> FirewallPolicy:
        """Create a firewall policy between two zones.

        It takes effect right away, at the end of the zone pair's user
        policies: change the order to move it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy: The policy's settings.
        """
        ...

    @method.put("/{policy_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(
        self, site_id: UUID, policy_id: UUID, policy: Annotated[FirewallPolicyCreateUpdate, Json()]
    ) -> FirewallPolicy:
        """Replace a firewall policy's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
            policy: The policy's settings, all of them.
        """
        ...

    @method.get("/{policy_id}")
    async def _get_raw(self, site_id: UUID, policy_id: UUID) -> dict[str, Any]: ...

    @method.put("/{policy_id}")
    async def _put_raw(
        self, site_id: UUID, policy_id: UUID, body: Annotated[dict[str, Any], Json()]
    ) -> FirewallPolicy: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, policy_id: UUID, changes: dict[str, Any]) -> FirewallPolicy:
        """Change some of a firewall policy's settings, keeping the rest.

        It fetches the firewall policy's current settings, applies only
        `changes`, checks the result, and saves it, so the settings not named
        stay, including any siteline doesn't know. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The firewall policy's ID, from the policy list.
            changes: The settings to change, by the names its details have, such
                as `{"enabled": false}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, policy_id)
        return await self._put_raw(site_id, policy_id, EDIT_POLICY(raw, changes))

    @method.patch("/{policy_id}", tool_options=CHANGES, dump_options=SEND_GIVEN)
    async def set_logging(
        self,
        site_id: UUID,
        policy_id: UUID,
        logging_enabled: Annotated[bool | None, Json(alias="loggingEnabled")] = None,
        report_flow_enabled: Annotated[bool | None, Json(alias="reportFlowEnabled")] = None,
    ) -> FirewallPolicy:
        """Turn a firewall policy's logging on or off, even a predefined one's.

        Turning it off hides the traffic it matches from the admin's logs and
        Insights. What the policy allows or blocks doesn't change.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
            logging_enabled: Whether matched traffic goes to the syslog.
            report_flow_enabled: Whether matched traffic shows in Insights
                Flows.
        """
        ...

    @method.delete("/{policy_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, policy_id: UUID) -> None:
        """Delete a user-defined firewall policy; it stops applying right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the policy list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[FirewallPolicy]:
        """Yield every firewall policy of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as
                `metadata.origin.eq('USER_DEFINED')`.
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
    ) -> Page[FirewallPolicy]:
        """List the site's firewall policies, a page at a time.

        Each has its source and destination zone, action (`ALLOW`, `BLOCK` or
        `REJECT`), matching, `index` and whether it's enabled. Predefined
        policies have `metadata.origin` `SYSTEM_DEFINED`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`,
                `source.zoneId`, `destination.zoneId` or `metadata.origin`,
                such as `metadata.origin.eq('USER_DEFINED')`.
        """
        ...
