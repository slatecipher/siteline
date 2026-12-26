"""Switch ACL rules, under `/sites/{site_id}/acl-rules`."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Any
from uuid import UUID

from clientx import AsyncResource, Json, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import tool

from siteline._constants import ADDS, CHANGES
from siteline.network._edit import Edit
from siteline.network._resources._common import SEND_SET, Filter, Limit, Offset, PageSize
from siteline.network.models import AclRule, AclRuleOrdering, IpAclRuleCreateUpdate, MacAclRuleCreateUpdate, Page

# A plain union: see `NetworkBody` in networks.py.
type AclRuleBody = IpAclRuleCreateUpdate | MacAclRuleCreateUpdate


# How `edit` turns changes into a body: see `siteline.network._edit`.
EDIT_RULE = Edit(AclRule, AclRuleBody)


class AclRules(Resource, prefix="/sites/{site_id}/acl-rules", tags=["acl"]):
    """The site's ACL rules: IP and MAC rules the switches enforce."""

    @method.get("/ordering")
    def get_order(self, site_id: UUID) -> AclRuleOrdering:
        """Fetch the order of the user-defined ACL rules.

        It returns only their IDs: the first rule that matches decides. Start
        from it to reorder them with `acl_rules_set_order`. For what each rule
        does, use `acl_rules_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
        """
        ...

    @method.put("/ordering", tool_options=CHANGES, dump_options=SEND_SET)
    def set_order(self, site_id: UUID, order: Annotated[AclRuleOrdering, Json()]) -> AclRuleOrdering:
        """Reorder the user-defined ACL rules; the first that matches decides.

        List every user-defined rule's ID, in the new order: start from the
        current order.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            order: Every user-defined rule's ID, first to last.
        """
        ...

    @method.get("/{rule_id}")
    def get(self, site_id: UUID, rule_id: UUID) -> AclRule:
        """Fetch one ACL rule: its action, matching and enforcing switches.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The rule's ID, from the ACL rule list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, rule: Annotated[AclRuleBody, Json()]) -> AclRule:
        """Create an ACL rule: allow or block IPv4 or MAC traffic.

        It's added after the other user-defined rules: reorder to move it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule: The rule: its `type`, `IPV4` or `MAC`, chooses its matching.
        """
        ...

    @method.put("/{rule_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(self, site_id: UUID, rule_id: UUID, rule: Annotated[AclRuleBody, Json()]) -> AclRule:
        """Replace an ACL rule's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Its position doesn't change (its
        `index` is ignored: reorder instead).

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The rule's ID, from the ACL rule list.
            rule: The rule's settings, all of them.
        """
        ...

    @method.get("/{rule_id}")
    def _get_raw(self, site_id: UUID, rule_id: UUID) -> dict[str, Any]: ...

    @method.put("/{rule_id}")
    def _put_raw(self, site_id: UUID, rule_id: UUID, body: Annotated[dict[str, Any], Json()]) -> AclRule: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, rule_id: UUID, changes: dict[str, Any]) -> AclRule:
        """Change some of an ACL rule's settings, keeping the rest.

        It fetches the ACL rule's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. Its position doesn't change:
        reorder instead.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The ACL rule's ID, from the ACL rule list.
            changes: The settings to change, by the names its details have, such
                as `{"enabled": false}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, rule_id)
        return self._put_raw(site_id, rule_id, EDIT_RULE(raw, changes))

    @method.delete("/{rule_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, rule_id: UUID) -> None:
        """Delete a user-defined ACL rule; the switches stop enforcing it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The rule's ID, from the ACL rule list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[AclRule]:
        """Yield every ACL rule of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('MAC')`.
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
    ) -> Page[AclRule]:
        """List the site's ACL rules, a page at a time.

        Each has its `type` (`IPV4` or `MAC`), action (`ALLOW` or `BLOCK`),
        source and destination, and the switches that enforce it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `enabled`,
                `name`, `description`, `action`, `index`, `protocolFilter`,
                `networkId`, `enforcingDeviceFilter.deviceIds`,
                `metadata.origin`, or the `sourceFilter.` and
                `destinationFilter.` properties `type`,
                `ipAddressesOrSubnets`, `portFilter`, `networkIds`,
                `macAddresses` and `prefixLength`, such as
                `action.eq('BLOCK')`.
        """
        ...


class AsyncAclRules(AsyncResource, prefix="/sites/{site_id}/acl-rules", tags=["acl"]):
    """The site's ACL rules: IP and MAC rules the switches enforce."""

    @method.get("/ordering")
    async def get_order(self, site_id: UUID) -> AclRuleOrdering:
        """Fetch the order of the user-defined ACL rules.

        It returns only their IDs: the first rule that matches decides. Start
        from it to reorder them with `acl_rules_set_order`. For what each rule
        does, use `acl_rules_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
        """
        ...

    @method.put("/ordering", tool_options=CHANGES, dump_options=SEND_SET)
    async def set_order(self, site_id: UUID, order: Annotated[AclRuleOrdering, Json()]) -> AclRuleOrdering:
        """Reorder the user-defined ACL rules; the first that matches decides.

        List every user-defined rule's ID, in the new order: start from the
        current order.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            order: Every user-defined rule's ID, first to last.
        """
        ...

    @method.get("/{rule_id}")
    async def get(self, site_id: UUID, rule_id: UUID) -> AclRule:
        """Fetch one ACL rule: its action, matching and enforcing switches.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The rule's ID, from the ACL rule list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, rule: Annotated[AclRuleBody, Json()]) -> AclRule:
        """Create an ACL rule: allow or block IPv4 or MAC traffic.

        It's added after the other user-defined rules: reorder to move it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule: The rule: its `type`, `IPV4` or `MAC`, chooses its matching.
        """
        ...

    @method.put("/{rule_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(self, site_id: UUID, rule_id: UUID, rule: Annotated[AclRuleBody, Json()]) -> AclRule:
        """Replace an ACL rule's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Its position doesn't change (its
        `index` is ignored: reorder instead).

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The rule's ID, from the ACL rule list.
            rule: The rule's settings, all of them.
        """
        ...

    @method.get("/{rule_id}")
    async def _get_raw(self, site_id: UUID, rule_id: UUID) -> dict[str, Any]: ...

    @method.put("/{rule_id}")
    async def _put_raw(self, site_id: UUID, rule_id: UUID, body: Annotated[dict[str, Any], Json()]) -> AclRule: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, rule_id: UUID, changes: dict[str, Any]) -> AclRule:
        """Change some of an ACL rule's settings, keeping the rest.

        It fetches the ACL rule's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. Its position doesn't change:
        reorder instead.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The ACL rule's ID, from the ACL rule list.
            changes: The settings to change, by the names its details have, such
                as `{"enabled": false}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, rule_id)
        return await self._put_raw(site_id, rule_id, EDIT_RULE(raw, changes))

    @method.delete("/{rule_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, rule_id: UUID) -> None:
        """Delete a user-defined ACL rule; the switches stop enforcing it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            rule_id: The rule's ID, from the ACL rule list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[AclRule]:
        """Yield every ACL rule of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('MAC')`.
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
    ) -> Page[AclRule]:
        """List the site's ACL rules, a page at a time.

        Each has its `type` (`IPV4` or `MAC`), action (`ALLOW` or `BLOCK`),
        source and destination, and the switches that enforce it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `enabled`,
                `name`, `description`, `action`, `index`, `protocolFilter`,
                `networkId`, `enforcingDeviceFilter.deviceIds`,
                `metadata.origin`, or the `sourceFilter.` and
                `destinationFilter.` properties `type`,
                `ipAddressesOrSubnets`, `portFilter`, `networkIds`,
                `macAddresses` and `prefixLength`, such as
                `action.eq('BLOCK')`.
        """
        ...
