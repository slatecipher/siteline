"""Hotspot guests and vouchers, under `/sites/{site_id}/hotspot`."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated
from uuid import UUID

from clientx import AsyncResource, Json, Query, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import ToolOptions

from siteline._constants import ADDS, CHANGES
from siteline.network._resources._common import (
    SEND_GIVEN,
    Filter,
    Limit,
    Offset,
    PageSize,
    VoucherLimit,
    VoucherPageSize,
)
from siteline.network.models import (
    HotspotGuest,
    HotspotGuestPersonalWifiPassword,
    HotspotGuestUnauthorizationResult,
    HotspotVoucherDetails,
    Page,
    VoucherCreationResult,
    VoucherDeletionResults,
)

type _RequiredFilter = Annotated[str, Query()]
type _Optional[T] = Annotated[T | None, Json()]


class Guests(Resource, prefix="/sites/{site_id}/hotspot/guests", tags=["hotspot"]):
    """The Hotspot's guests: devices let on through the guest portal."""

    @method.get("/{guest_id}")
    def get(self, site_id: UUID, guest_id: UUID) -> HotspotGuest:
        """Fetch one Hotspot guest: device, authorization, usage, details.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.delete("/{guest_id}", tool_options=CHANGES)
    def end_access(self, site_id: UUID, guest_id: UUID) -> HotspotGuestUnauthorizationResult:
        """End a Hotspot guest's network access now, and disconnect its device.

        Every active authorization of the device ends. The guest stays in the
        guest history, and can sign in again on the portal.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.delete(tool_options=ToolOptions(read_only=False, destructive=True, idempotent=False))
    def end_access_matching(self, site_id: UUID, filter: _RequiredFilter) -> HotspotGuestUnauthorizationResult:  # noqa: A002
        """End network access for every Hotspot guest that matches a filter.

        Such as all the guests in a room, or of one voucher. Each call ends up
        to 500 devices and says how many in `unauthorized_guest_device_count`:
        call it again until that's 0. End a voucher's guests before deleting
        the voucher.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: Which guests: a UniFi filter expression on `id`,
                `macAddress`, `authorization.authorizedAt`,
                `authorization.expiresAt`, `authorization.voucherId` or
                `guestDetails.roomNumber`, such as
                `guestDetails.roomNumber.eq('101')`.
        """
        ...

    @method.post("/{guest_id}/personal-wifi-password", tool_options=ToolOptions(destructive=True, idempotent=False))
    def issue_wifi_password(self, site_id: UUID, guest_id: UUID) -> HotspotGuestPersonalWifiPassword:
        """Issue a guest a new personal WiFi password, replacing the old one.

        The new password works within seconds, and the old one stops: the
        guest's devices must sign in again with the new one. It fails (409)
        when no password can be issued now. The password is hidden in the
        result.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.delete("/{guest_id}/personal-wifi-password", tool_options=CHANGES)
    def revoke_wifi_password(self, site_id: UUID, guest_id: UUID) -> None:
        """Revoke a guest's personal WiFi password: it stops working.

        While its access lasts, the guest can get a new one on the portal.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[HotspotGuest]:
        """Yield every Hotspot guest of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as
                `guestDetails.roomNumber.eq('101')`.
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
    ) -> Page[HotspotGuest]:
        """List the site's Hotspot guests, a page at a time.

        At most 10,000 match: past that, those whose access ends soonest are
        left out. Each has its device's MAC address, its authorization (when
        and how, and when it ends), its usage, and what it entered on the
        portal.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `macAddress`,
                `authorization.authorizedAt`, `authorization.expiresAt`,
                `authorization.voucherId` or `guestDetails.roomNumber`, such
                as `authorization.expiresAt.lt(2026-12-31)`.
        """
        ...


class Vouchers(Resource, prefix="/sites/{site_id}/hotspot/vouchers", tags=["hotspot"]):
    """The Hotspot's vouchers: codes guests enter on the portal to get on."""

    @method.get("/{voucher_id}")
    def get(self, site_id: UUID, voucher_id: UUID) -> HotspotVoucherDetails:
        """Fetch one voucher: its code, limits, and how many guests used it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            voucher_id: The voucher's ID, from the voucher list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_GIVEN)
    def create(
        self,
        site_id: UUID,
        name: Annotated[str, Json()],
        time_limit_minutes: Annotated[int, Json(alias="timeLimitMinutes")],
        count: _Optional[int] = None,
        authorized_guest_limit: Annotated[int | None, Json(alias="authorizedGuestLimit")] = None,
        data_usage_limit_mbytes: Annotated[int | None, Json(alias="dataUsageLimitMBytes")] = None,
        rx_rate_limit_kbps: Annotated[int | None, Json(alias="rxRateLimitKbps")] = None,
        tx_rate_limit_kbps: Annotated[int | None, Json(alias="txRateLimitKbps")] = None,
    ) -> VoucherCreationResult:
        """Create Hotspot vouchers, and return them with their codes.

        A guest enters a voucher's code on the Hotspot portal to get online. All
        those created share the same name and limits. Calling it again creates
        more. To let in a guest who's already connected, without a code, use
        `clients_authorize_guest`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            name: A note on the vouchers, such as `Conference day 1`.
            time_limit_minutes: How long a voucher gives access, from its
                first use, in minutes; later guests share the same end.
            count: How many vouchers to create, 1 to 1000; one if left out.
            authorized_guest_limit: How many guests may use one voucher.
            data_usage_limit_mbytes: The most data, in megabytes.
            rx_rate_limit_kbps: The download limit, in kilobits per second.
            tx_rate_limit_kbps: The upload limit, in kilobits per second.
        """
        ...

    @method.delete("/{voucher_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, voucher_id: UUID) -> VoucherDeletionResults:
        """Delete a voucher: its code no longer works on the portal.

        Guests already on keep their access: end it first with the guests'
        end-access tool, filtering on `authorization.voucherId`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            voucher_id: The voucher's ID, from the voucher list.
        """
        ...

    @method.delete(tool_options=CHANGES)
    def delete_matching(self, site_id: UUID, filter: _RequiredFilter) -> VoucherDeletionResults:  # noqa: A002
        """Delete every voucher that matches a filter, such as the expired ones.

        Their codes no longer work on the portal. Check what matches first, with
        the same filter in `vouchers_list`. To delete one voucher, use
        `vouchers_delete`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: Which vouchers: a UniFi filter expression on `id`,
                `createdAt`, `name`, `code`, `authorizedGuestLimit`,
                `authorizedGuestCount`, `activatedAt`, `expiresAt`, `expired`,
                `timeLimitMinutes`, `dataUsageLimitMBytes`, `rxRateLimitKbps`
                or `txRateLimitKbps`, such as `expired.eq(true)`.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: VoucherPageSize = 1000,
    ) -> Iterator[HotspotVoucherDetails]:
        """Yield every voucher of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `expired.eq(false)`.
            limit: Items per request, 1 to 1000.
        """
        ...

    @method.get()
    def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: VoucherLimit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[HotspotVoucherDetails]:
        """List the site's Hotspot vouchers, a page at a time.

        Each has its code, note, limits, when it was first used and when it
        expires, and how many guests used it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 1000; 100 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `createdAt`, `name`,
                `code`, `authorizedGuestLimit`, `authorizedGuestCount`,
                `activatedAt`, `expiresAt`, `expired`, `timeLimitMinutes`,
                `dataUsageLimitMBytes`, `rxRateLimitKbps` or
                `txRateLimitKbps`, such as `expired.eq(false)`.
        """
        ...


class AsyncGuests(AsyncResource, prefix="/sites/{site_id}/hotspot/guests", tags=["hotspot"]):
    """The Hotspot's guests: devices let on through the guest portal."""

    @method.get("/{guest_id}")
    async def get(self, site_id: UUID, guest_id: UUID) -> HotspotGuest:
        """Fetch one Hotspot guest: device, authorization, usage, details.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.delete("/{guest_id}", tool_options=CHANGES)
    async def end_access(self, site_id: UUID, guest_id: UUID) -> HotspotGuestUnauthorizationResult:
        """End a Hotspot guest's network access now, and disconnect its device.

        Every active authorization of the device ends. The guest stays in the
        guest history, and can sign in again on the portal.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.delete(tool_options=ToolOptions(read_only=False, destructive=True, idempotent=False))
    async def end_access_matching(self, site_id: UUID, filter: _RequiredFilter) -> HotspotGuestUnauthorizationResult:  # noqa: A002
        """End network access for every Hotspot guest that matches a filter.

        Such as all the guests in a room, or of one voucher. Each call ends up
        to 500 devices and says how many in `unauthorized_guest_device_count`:
        call it again until that's 0. End a voucher's guests before deleting
        the voucher.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: Which guests: a UniFi filter expression on `id`,
                `macAddress`, `authorization.authorizedAt`,
                `authorization.expiresAt`, `authorization.voucherId` or
                `guestDetails.roomNumber`, such as
                `guestDetails.roomNumber.eq('101')`.
        """
        ...

    @method.post("/{guest_id}/personal-wifi-password", tool_options=ToolOptions(destructive=True, idempotent=False))
    async def issue_wifi_password(self, site_id: UUID, guest_id: UUID) -> HotspotGuestPersonalWifiPassword:
        """Issue a guest a new personal WiFi password, replacing the old one.

        The new password works within seconds, and the old one stops: the
        guest's devices must sign in again with the new one. It fails (409)
        when no password can be issued now. The password is hidden in the
        result.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.delete("/{guest_id}/personal-wifi-password", tool_options=CHANGES)
    async def revoke_wifi_password(self, site_id: UUID, guest_id: UUID) -> None:
        """Revoke a guest's personal WiFi password: it stops working.

        While its access lasts, the guest can get a new one on the portal.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            guest_id: The guest's ID, from the guest list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[HotspotGuest]:
        """Yield every Hotspot guest of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as
                `guestDetails.roomNumber.eq('101')`.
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
    ) -> Page[HotspotGuest]:
        """List the site's Hotspot guests, a page at a time.

        At most 10,000 match: past that, those whose access ends soonest are
        left out. Each has its device's MAC address, its authorization (when
        and how, and when it ends), its usage, and what it entered on the
        portal.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `macAddress`,
                `authorization.authorizedAt`, `authorization.expiresAt`,
                `authorization.voucherId` or `guestDetails.roomNumber`, such
                as `authorization.expiresAt.lt(2026-12-31)`.
        """
        ...


class AsyncVouchers(AsyncResource, prefix="/sites/{site_id}/hotspot/vouchers", tags=["hotspot"]):
    """The Hotspot's vouchers: codes guests enter on the portal to get on."""

    @method.get("/{voucher_id}")
    async def get(self, site_id: UUID, voucher_id: UUID) -> HotspotVoucherDetails:
        """Fetch one voucher: its code, limits, and how many guests used it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            voucher_id: The voucher's ID, from the voucher list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_GIVEN)
    async def create(
        self,
        site_id: UUID,
        name: Annotated[str, Json()],
        time_limit_minutes: Annotated[int, Json(alias="timeLimitMinutes")],
        count: _Optional[int] = None,
        authorized_guest_limit: Annotated[int | None, Json(alias="authorizedGuestLimit")] = None,
        data_usage_limit_mbytes: Annotated[int | None, Json(alias="dataUsageLimitMBytes")] = None,
        rx_rate_limit_kbps: Annotated[int | None, Json(alias="rxRateLimitKbps")] = None,
        tx_rate_limit_kbps: Annotated[int | None, Json(alias="txRateLimitKbps")] = None,
    ) -> VoucherCreationResult:
        """Create Hotspot vouchers, and return them with their codes.

        A guest enters a voucher's code on the Hotspot portal to get online. All
        those created share the same name and limits. Calling it again creates
        more. To let in a guest who's already connected, without a code, use
        `clients_authorize_guest`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            name: A note on the vouchers, such as `Conference day 1`.
            time_limit_minutes: How long a voucher gives access, from its
                first use, in minutes; later guests share the same end.
            count: How many vouchers to create, 1 to 1000; one if left out.
            authorized_guest_limit: How many guests may use one voucher.
            data_usage_limit_mbytes: The most data, in megabytes.
            rx_rate_limit_kbps: The download limit, in kilobits per second.
            tx_rate_limit_kbps: The upload limit, in kilobits per second.
        """
        ...

    @method.delete("/{voucher_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, voucher_id: UUID) -> VoucherDeletionResults:
        """Delete a voucher: its code no longer works on the portal.

        Guests already on keep their access: end it first with the guests'
        end-access tool, filtering on `authorization.voucherId`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            voucher_id: The voucher's ID, from the voucher list.
        """
        ...

    @method.delete(tool_options=CHANGES)
    async def delete_matching(self, site_id: UUID, filter: _RequiredFilter) -> VoucherDeletionResults:  # noqa: A002
        """Delete every voucher that matches a filter, such as the expired ones.

        Their codes no longer work on the portal. Check what matches first, with
        the same filter in `vouchers_list`. To delete one voucher, use
        `vouchers_delete`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: Which vouchers: a UniFi filter expression on `id`,
                `createdAt`, `name`, `code`, `authorizedGuestLimit`,
                `authorizedGuestCount`, `activatedAt`, `expiresAt`, `expired`,
                `timeLimitMinutes`, `dataUsageLimitMBytes`, `rxRateLimitKbps`
                or `txRateLimitKbps`, such as `expired.eq(true)`.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: VoucherPageSize = 1000,
    ) -> AsyncIterator[HotspotVoucherDetails]:
        """Yield every voucher of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `expired.eq(false)`.
            limit: Items per request, 1 to 1000.
        """
        ...

    @method.get()
    async def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: VoucherLimit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[HotspotVoucherDetails]:
        """List the site's Hotspot vouchers, a page at a time.

        Each has its code, note, limits, when it was first used and when it
        expires, and how many guests used it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 1000; 100 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `createdAt`, `name`,
                `code`, `authorizedGuestLimit`, `authorizedGuestCount`,
                `activatedAt`, `expiresAt`, `expired`, `timeLimitMinutes`,
                `dataUsageLimitMBytes`, `rxRateLimitKbps` or
                `txRateLimitKbps`, such as `expired.eq(false)`.
        """
        ...
