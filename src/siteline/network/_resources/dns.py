"""DNS policies, under `/sites/{site_id}/dns/policies`."""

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
    DnsAaaaRecordCreateUpdate,
    DnsARecordCreateUpdate,
    DnsCnameRecordCreateUpdate,
    DnsForwardDomainPolicyCreateUpdate,
    DnsMxRecordCreateUpdate,
    DnsPolicy,
    DnsSrvRecordCreateUpdate,
    DnsTxtRecordCreateUpdate,
    Page,
)

# A plain union: see `NetworkBody` in networks.py.
type DnsPolicyBody = (
    DnsARecordCreateUpdate
    | DnsAaaaRecordCreateUpdate
    | DnsCnameRecordCreateUpdate
    | DnsMxRecordCreateUpdate
    | DnsTxtRecordCreateUpdate
    | DnsSrvRecordCreateUpdate
    | DnsForwardDomainPolicyCreateUpdate
)


# How `edit` turns changes into a body: see `siteline.network._edit`.
EDIT_POLICY = Edit(DnsPolicy, DnsPolicyBody)


class DnsPolicies(Resource, prefix="/sites/{site_id}/dns/policies", tags=["dns"]):
    """The gateway's DNS policies: local records and forwarded domains."""

    @method.get("/{policy_id}")
    def get(self, site_id: UUID, policy_id: UUID) -> DnsPolicy:
        """Fetch one DNS policy: a local record, or a forwarded domain.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the DNS policy list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, policy: Annotated[DnsPolicyBody, Json()]) -> DnsPolicy:
        """Create a DNS policy: a local record, or a forwarded domain.

        Its `type` chooses which: `A_RECORD`, `AAAA_RECORD`, `CNAME_RECORD`,
        `MX_RECORD`, `TXT_RECORD`, `SRV_RECORD`, or `FORWARD_DOMAIN` to send a
        domain's queries to another server.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy: The policy's settings.
        """
        ...

    @method.put("/{policy_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(self, site_id: UUID, policy_id: UUID, policy: Annotated[DnsPolicyBody, Json()]) -> DnsPolicy:
        """Replace a DNS policy's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the DNS policy list.
            policy: The policy's settings, all of them.
        """
        ...

    @method.get("/{policy_id}")
    def _get_raw(self, site_id: UUID, policy_id: UUID) -> dict[str, Any]: ...

    @method.put("/{policy_id}")
    def _put_raw(self, site_id: UUID, policy_id: UUID, body: Annotated[dict[str, Any], Json()]) -> DnsPolicy: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, policy_id: UUID, changes: dict[str, Any]) -> DnsPolicy:
        """Change some of a DNS policy's settings, keeping the rest.

        It fetches the DNS policy's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The DNS policy's ID, from the DNS policy list.
            changes: The settings to change, by the names its details have, such
                as `{"ttl_seconds": 300}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, policy_id)
        return self._put_raw(site_id, policy_id, EDIT_POLICY(raw, changes))

    @method.delete("/{policy_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, policy_id: UUID) -> None:
        """Delete a DNS policy: the gateway stops applying it.

        A local record's name no longer gets its answer, and a forwarded domain
        is no longer forwarded. To turn it off but keep it, set `enabled` to
        false with `dns_policies_edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the DNS policy list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[DnsPolicy]:
        """Yield every DNS policy of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('A_RECORD')`.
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
    ) -> Page[DnsPolicy]:
        """List the site's DNS policies, a page at a time.

        Each is a local record or a forward, by `type`, with its domain and
        value.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `enabled`,
                `domain`, `ipv4Address`, `ipv6Address`, `targetDomain`,
                `mailServerDomain`, `text`, `serverDomain`, `ipAddress`,
                `ttlSeconds`, `priority`, `service`, `protocol`, `port` or
                `weight`, such as `domain.like('*.lan')`.
        """
        ...


class AsyncDnsPolicies(AsyncResource, prefix="/sites/{site_id}/dns/policies", tags=["dns"]):
    """The gateway's DNS policies: local records and forwarded domains."""

    @method.get("/{policy_id}")
    async def get(self, site_id: UUID, policy_id: UUID) -> DnsPolicy:
        """Fetch one DNS policy: a local record, or a forwarded domain.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the DNS policy list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, policy: Annotated[DnsPolicyBody, Json()]) -> DnsPolicy:
        """Create a DNS policy: a local record, or a forwarded domain.

        Its `type` chooses which: `A_RECORD`, `AAAA_RECORD`, `CNAME_RECORD`,
        `MX_RECORD`, `TXT_RECORD`, `SRV_RECORD`, or `FORWARD_DOMAIN` to send a
        domain's queries to another server.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy: The policy's settings.
        """
        ...

    @method.put("/{policy_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(self, site_id: UUID, policy_id: UUID, policy: Annotated[DnsPolicyBody, Json()]) -> DnsPolicy:
        """Replace a DNS policy's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the DNS policy list.
            policy: The policy's settings, all of them.
        """
        ...

    @method.get("/{policy_id}")
    async def _get_raw(self, site_id: UUID, policy_id: UUID) -> dict[str, Any]: ...

    @method.put("/{policy_id}")
    async def _put_raw(self, site_id: UUID, policy_id: UUID, body: Annotated[dict[str, Any], Json()]) -> DnsPolicy: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, policy_id: UUID, changes: dict[str, Any]) -> DnsPolicy:
        """Change some of a DNS policy's settings, keeping the rest.

        It fetches the DNS policy's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. It takes effect right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The DNS policy's ID, from the DNS policy list.
            changes: The settings to change, by the names its details have, such
                as `{"ttl_seconds": 300}`. A nested object is merged into the
                current one, unless its `type` (or other kind) changes; a list
                replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, policy_id)
        return await self._put_raw(site_id, policy_id, EDIT_POLICY(raw, changes))

    @method.delete("/{policy_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, policy_id: UUID) -> None:
        """Delete a DNS policy: the gateway stops applying it.

        A local record's name no longer gets its answer, and a forwarded domain
        is no longer forwarded. To turn it off but keep it, set `enabled` to
        false with `dns_policies_edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            policy_id: The policy's ID, from the DNS policy list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[DnsPolicy]:
        """Yield every DNS policy of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('A_RECORD')`.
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
    ) -> Page[DnsPolicy]:
        """List the site's DNS policies, a page at a time.

        Each is a local record or a forward, by `type`, with its domain and
        value.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `enabled`,
                `domain`, `ipv4Address`, `ipv6Address`, `targetDomain`,
                `mailServerDomain`, `text`, `serverDomain`, `ipAddress`,
                `ttlSeconds`, `priority`, `service`, `protocol`, `port` or
                `weight`, such as `domain.like('*.lan')`.
        """
        ...
