# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `hotspot` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import Field

from siteline._model_base import ApiModel, Secret
from siteline.network.models._common import GuestAuthorizationDetails

__all__ = [
    "HotspotGuest",
    "HotspotGuestDetails",
    "HotspotGuestPersonalWifiPassword",
    "HotspotGuestUnauthorizationResult",
    "HotspotVoucherCreationRequest",
    "HotspotVoucherDetails",
    "VoucherCreationResult",
    "VoucherDeletionResults",
]


class HotspotGuest(ApiModel):
    """Hotspot guest"""

    authorization: GuestAuthorizationDetails
    guest_details: Annotated[
        HotspotGuestDetails | None,
        Field(
            alias="guestDetails",
            description="(Optional) what the guest entered on the Hotspot portal; left out when nothing was entered",
        ),
    ] = None
    id: Annotated[UUID, Field(description="ID of the guest authorization")]
    mac_address: Annotated[
        str, Field(alias="macAddress", description="MAC address of the guest's device, in lowercase")
    ]
    personal_wifi_password: Annotated[
        HotspotGuestPersonalWifiPassword | None,
        Field(
            alias="personalWifiPassword",
            description="(Optional) the guest's own WiFi password, when personal WiFi passwords are on",
        ),
    ] = None


class HotspotGuestDetails(ApiModel):
    """Hotspot guest details"""

    email: Annotated[
        str | None,
        Field(
            description="(Optional) email address the guest entered on the Hotspot portal; for admin API keys only, and only when\nthe site's guest data consent allows sharing it"
        ),
    ] = None
    first_name: Annotated[
        str | None,
        Field(
            alias="firstName",
            description="(Optional) first name the guest entered on the Hotspot portal; for admin API keys only, and only when the\nsite's guest data consent allows sharing it",
        ),
    ] = None
    last_name: Annotated[
        str | None,
        Field(
            alias="lastName",
            description="(Optional) last name the guest entered on the Hotspot portal; for admin API keys only, and only when the\nsite's guest data consent allows sharing it",
        ),
    ] = None
    room_number: Annotated[
        str | None,
        Field(alias="roomNumber", description="(Optional) room number the guest entered on the Hotspot portal"),
    ] = None


class HotspotGuestPersonalWifiPassword(ApiModel):
    """Hotspot guest personal WiFi password"""

    chosen_by_guest: Annotated[
        bool, Field(alias="chosenByGuest", description="Whether the guest chose the password on the Hotspot portal")
    ]
    password: Annotated[
        Secret | None,
        Field(
            description="(Optional) the password; left out for read-only API keys and for a password the guest chose"
        ),
    ] = None
    ssid: Annotated[str, Field(description="Name of the WiFi the password joins")]


class HotspotGuestUnauthorizationResult(ApiModel):
    """Hotspot guest unauthorization result"""

    unauthorized_guest_device_count: Annotated[
        int,
        Field(
            alias="unauthorizedGuestDeviceCount", description="Number of guest devices whose access ended in this call"
        ),
    ]


class HotspotVoucherCreationRequest(ApiModel):
    """Hotspot voucher creation request"""

    authorized_guest_limit: Annotated[
        int | None,
        Field(
            alias="authorizedGuestLimit",
            description="(Optional) limit for how many different guests can use the same voucher to authorize network access",
        ),
    ] = None
    count: Annotated[int | None, Field(description="Number of vouchers to generate")] = None
    data_usage_limit_mbytes: Annotated[
        int | None, Field(alias="dataUsageLimitMBytes", description="(Optional) data usage limit in megabytes")
    ] = None
    name: Annotated[str, Field(description="Voucher note, duplicated across all generated vouchers")]
    rx_rate_limit_kbps: Annotated[
        int | None, Field(alias="rxRateLimitKbps", description="(Optional) download rate limit in kilobits per second")
    ] = None
    time_limit_minutes: Annotated[
        int,
        Field(
            alias="timeLimitMinutes",
            description="How long (in minutes) the voucher will provide access to the network since authorization of the first guest.\nSubsequently connected guests, if allowed, will share the same expiration time.",
        ),
    ]
    tx_rate_limit_kbps: Annotated[
        int | None, Field(alias="txRateLimitKbps", description="(Optional) upload rate limit in kilobits per second")
    ] = None


class HotspotVoucherDetails(ApiModel):
    """Hotspot voucher details"""

    activated_at: Annotated[
        datetime | None,
        Field(
            alias="activatedAt",
            description="(Optional) timestamp when the voucher has been activated (authorization time of the first guest)",
        ),
    ] = None
    authorized_guest_count: Annotated[
        int,
        Field(
            alias="authorizedGuestCount",
            description="For how many guests the voucher has been used to authorize network access",
        ),
    ]
    authorized_guest_limit: Annotated[
        int | None,
        Field(
            alias="authorizedGuestLimit",
            description="(Optional) limit for how many different guests can use the same voucher to authorize network access",
        ),
    ] = None
    code: Annotated[str, Field(description="Secret code to active the voucher using the Hotspot portal")]
    created_at: Annotated[datetime, Field(alias="createdAt")]
    data_usage_limit_mbytes: Annotated[
        int | None, Field(alias="dataUsageLimitMBytes", description="(Optional) data usage limit in megabytes")
    ] = None
    expired: Annotated[
        bool,
        Field(description="Whether the voucher has been expired and can no longer be used to authorize network access"),
    ]
    expires_at: Annotated[
        datetime | None,
        Field(
            alias="expiresAt",
            description="(Optional) timestamp when the voucher will become expired. All guests using the voucher will be unauthorized from network access",
        ),
    ] = None
    id: UUID
    name: Annotated[str, Field(description="Voucher note, may contain duplicate values across multiple vouchers")]
    rx_rate_limit_kbps: Annotated[
        int | None, Field(alias="rxRateLimitKbps", description="(Optional) download rate limit in kilobits per second")
    ] = None
    time_limit_minutes: Annotated[
        int,
        Field(
            alias="timeLimitMinutes",
            description="How long (in minutes) the voucher will provide access to the network since authorization of the first guest.\nSubsequently connected guests, if allowed, will share the same expiration time.",
        ),
    ]
    tx_rate_limit_kbps: Annotated[
        int | None, Field(alias="txRateLimitKbps", description="(Optional) upload rate limit in kilobits per second")
    ] = None


class VoucherCreationResult(ApiModel):
    """Voucher creation result"""

    vouchers: list[HotspotVoucherDetails] | None = None


class VoucherDeletionResults(ApiModel):
    """Voucher deletion results"""

    vouchers_deleted: Annotated[int | None, Field(alias="vouchersDeleted")] = None
