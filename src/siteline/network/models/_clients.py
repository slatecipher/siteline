# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `clients` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import GuestAuthorizationDetails

__all__ = [
    "ClientAccessOverview",
    "ClientActionRequest",
    "ClientActionResponse",
    "ClientDetails",
    "ClientOverview",
    "DefaultClientAccessDetails",
    "DefaultClientAccessOverview",
    "GuestAccessAuthorizationRequest",
    "GuestAccessAuthorizationResponse",
    "GuestAccessDetails",
    "GuestAccessOverview",
    "GuestAccessUnauthorizationRequest",
    "GuestAccessUnauthorizationResponse",
    "LocalClientAccessDetails",
    "LocalClientAccessOverview",
    "OtherClientActionRequest",
    "OtherClientActionResponse",
    "OtherClientDetails",
    "OtherClientOverview",
    "OtherLocalClientAccessDetails",
    "OtherLocalClientAccessOverview",
    "OtherTeleportClientAccessDetails",
    "OtherTeleportClientAccessOverview",
    "OtherVpnClientAccessDetails",
    "OtherVpnClientAccessOverview",
    "TeleportClientAccessDetails",
    "TeleportClientAccessOverview",
    "TeleportClientConnectionDetails",
    "TeleportClientConnectionOverview",
    "VpnClientAccessDetails",
    "VpnClientAccessOverview",
    "VpnClientConnectionDetails",
    "VpnClientConnectionOverview",
    "WiredClientDetails",
    "WiredClientOverview",
    "WirelessClientDetails",
    "WirelessClientOverview",
]


class ClientAccessOverview(ApiModel):
    """Client access overview"""

    pass


type ClientActionRequest = Annotated[
    Annotated[GuestAccessAuthorizationRequest, Tag("GuestAccessAuthorizationRequest")]
    | Annotated[GuestAccessUnauthorizationRequest, Tag("GuestAccessUnauthorizationRequest")]
    | Annotated[OtherClientActionRequest, Tag("OtherClientActionRequest")],
    Discriminator(
        tag_of(
            "action",
            "action",
            {
                "AUTHORIZE_GUEST_ACCESS": "GuestAccessAuthorizationRequest",
                "UNAUTHORIZE_GUEST_ACCESS": "GuestAccessUnauthorizationRequest",
            },
            "OtherClientActionRequest",
        )
    ),
]
"""Client action request: one of its variants, by `action`; `OtherClientActionRequest` for one siteline doesn't know."""


type ClientActionResponse = Annotated[
    Annotated[GuestAccessAuthorizationResponse, Tag("GuestAccessAuthorizationResponse")]
    | Annotated[GuestAccessUnauthorizationResponse, Tag("GuestAccessUnauthorizationResponse")]
    | Annotated[OtherClientActionResponse, Tag("OtherClientActionResponse")],
    Discriminator(
        tag_of(
            "action",
            "action",
            {
                "AUTHORIZE_GUEST_ACCESS": "GuestAccessAuthorizationResponse",
                "UNAUTHORIZE_GUEST_ACCESS": "GuestAccessUnauthorizationResponse",
            },
            "OtherClientActionResponse",
        )
    ),
]
"""Client action response: one of its variants, by `action`; `OtherClientActionResponse` for one siteline doesn't know."""


type ClientDetails = Annotated[
    Annotated[TeleportClientConnectionDetails, Tag("TeleportClientConnectionDetails")]
    | Annotated[VpnClientConnectionDetails, Tag("VpnClientConnectionDetails")]
    | Annotated[WiredClientDetails, Tag("WiredClientDetails")]
    | Annotated[WirelessClientDetails, Tag("WirelessClientDetails")]
    | Annotated[OtherClientDetails, Tag("OtherClientDetails")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "TELEPORT": "TeleportClientConnectionDetails",
                "VPN": "VpnClientConnectionDetails",
                "WIRED": "WiredClientDetails",
                "WIRELESS": "WirelessClientDetails",
            },
            "OtherClientDetails",
        )
    ),
]
"""Client details: one of its variants, by `type`; `OtherClientDetails` for one siteline doesn't know."""


type ClientOverview = Annotated[
    Annotated[TeleportClientConnectionOverview, Tag("TeleportClientConnectionOverview")]
    | Annotated[VpnClientConnectionOverview, Tag("VpnClientConnectionOverview")]
    | Annotated[WiredClientOverview, Tag("WiredClientOverview")]
    | Annotated[WirelessClientOverview, Tag("WirelessClientOverview")]
    | Annotated[OtherClientOverview, Tag("OtherClientOverview")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "TELEPORT": "TeleportClientConnectionOverview",
                "VPN": "VpnClientConnectionOverview",
                "WIRED": "WiredClientOverview",
                "WIRELESS": "WirelessClientOverview",
            },
            "OtherClientOverview",
        )
    ),
]
"""Client overview: one of its variants, by `type`; `OtherClientOverview` for one siteline doesn't know."""


class DefaultClientAccessDetails(ApiModel):
    """Default client access details"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DEFAULT"] = "DEFAULT"


class DefaultClientAccessOverview(ApiModel):
    """Default client access overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DEFAULT"] = "DEFAULT"


class GuestAccessAuthorizationRequest(ApiModel):
    """Authorizes network access to a guest client. Client must be a guest.
    This action cancels existing active authorization (if exists), creates a new one with new limits
    and resets guest traffic counters."""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["AUTHORIZE_GUEST_ACCESS"] = "AUTHORIZE_GUEST_ACCESS"
    data_usage_limit_mbytes: Annotated[
        int | None, Field(alias="dataUsageLimitMBytes", description="(Optional) data usage limit in megabytes")
    ] = None
    rx_rate_limit_kbps: Annotated[
        int | None, Field(alias="rxRateLimitKbps", description="(Optional) download rate limit in kilobits per second")
    ] = None
    time_limit_minutes: Annotated[
        int | None,
        Field(
            alias="timeLimitMinutes",
            description="(Optional) how long (in minutes) the guest will be authorized to access the network.\nIf not specified, the default limit is used from the site settings",
        ),
    ] = None
    tx_rate_limit_kbps: Annotated[
        int | None, Field(alias="txRateLimitKbps", description="(Optional) upload rate limit in kilobits per second")
    ] = None


class GuestAccessAuthorizationResponse(ApiModel):
    """Guest access authorization response"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["AUTHORIZE_GUEST_ACCESS"] = "AUTHORIZE_GUEST_ACCESS"
    granted_authorization: Annotated[
        GuestAuthorizationDetails, Field(alias="grantedAuthorization", description="Granted guest authorization")
    ]
    revoked_authorization: Annotated[
        GuestAuthorizationDetails | None,
        Field(
            alias="revokedAuthorization",
            description="(Optional) Revoked authorization in case the guest was already authorized at the time of this request",
        ),
    ] = None


class GuestAccessDetails(ApiModel):
    """Guest access details"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["GUEST"] = "GUEST"
    authorization: GuestAuthorizationDetails | None = None
    authorized: bool


class GuestAccessOverview(ApiModel):
    """Guest access overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["GUEST"] = "GUEST"
    authorized: bool


class GuestAccessUnauthorizationRequest(ApiModel):
    """Unauthorizes network access and disconnects a guest client."""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["UNAUTHORIZE_GUEST_ACCESS"] = "UNAUTHORIZE_GUEST_ACCESS"


class GuestAccessUnauthorizationResponse(ApiModel):
    """Guest access unauthorization response"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["UNAUTHORIZE_GUEST_ACCESS"] = "UNAUTHORIZE_GUEST_ACCESS"
    revoked_authorization: Annotated[
        GuestAuthorizationDetails, Field(alias="revokedAuthorization", description="Revoked guest authorization")
    ]


type LocalClientAccessDetails = Annotated[
    Annotated[DefaultClientAccessDetails, Tag("DefaultClientAccessDetails")]
    | Annotated[GuestAccessDetails, Tag("GuestAccessDetails")]
    | Annotated[OtherLocalClientAccessDetails, Tag("OtherLocalClientAccessDetails")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"DEFAULT": "DefaultClientAccessDetails", "GUEST": "GuestAccessDetails"},
            "OtherLocalClientAccessDetails",
        )
    ),
]
"""Represents the type of network access and/or any applicable authorization status the client is using.

- **Wired clients** may have direct access without additional authorization.
- **Wireless clients** can be connected via a protected network or an open network
  that may require additional authorization (e.g., a guest portal).
- **VPN clients** may have different authorization mechanisms.

Currently, the only two supported access types are `GUEST` (used for wired and wireless guest clients)
and `DEFAULT` (a placeholder, which might be refined in the future releases, used for all other clients).

Filtering is possible by `access.type`, for example `access.type.eq('GUEST')` to list guest clients: one of its variants, by `type`; `OtherLocalClientAccessDetails` for one siteline doesn't know."""


type LocalClientAccessOverview = Annotated[
    Annotated[DefaultClientAccessOverview, Tag("DefaultClientAccessOverview")]
    | Annotated[GuestAccessOverview, Tag("GuestAccessOverview")]
    | Annotated[OtherLocalClientAccessOverview, Tag("OtherLocalClientAccessOverview")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"DEFAULT": "DefaultClientAccessOverview", "GUEST": "GuestAccessOverview"},
            "OtherLocalClientAccessOverview",
        )
    ),
]
"""Represents the type of network access and/or any applicable authorization status the client is using.

- **Wired clients** may have direct access without additional authorization.
- **Wireless clients** can be connected via a protected network or an open network
  that may require additional authorization (e.g., a guest portal).
- **VPN clients** may have different authorization mechanisms.

Currently, the only two supported access types are `GUEST` (used for wired and wireless guest clients)
and `DEFAULT` (a placeholder, which might be refined in the future releases, used for all other clients).

Filtering is possible by `access.type`, for example `access.type.eq('GUEST')` to list guest clients: one of its variants, by `type`; `OtherLocalClientAccessOverview` for one siteline doesn't know."""


class OtherClientActionRequest(ApiModel):
    """A variant of `ClientActionRequest` siteline doesn't know yet: its common fields."""

    action: Annotated[
        str, Field(json_schema_extra={"not": {"enum": ["AUTHORIZE_GUEST_ACCESS", "UNAUTHORIZE_GUEST_ACCESS"]}})
    ]


class OtherClientActionResponse(ApiModel):
    """A variant of `ClientActionResponse` siteline doesn't know yet: its common fields."""

    action: Annotated[
        str, Field(json_schema_extra={"not": {"enum": ["AUTHORIZE_GUEST_ACCESS", "UNAUTHORIZE_GUEST_ACCESS"]}})
    ]


class OtherClientDetails(ApiModel):
    """A variant of `ClientDetails` siteline doesn't know yet: its common fields."""

    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    name: str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["TELEPORT", "VPN", "WIRED", "WIRELESS"]}})]


class OtherClientOverview(ApiModel):
    """A variant of `ClientOverview` siteline doesn't know yet: its common fields."""

    access: ClientAccessOverview
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    name: str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["TELEPORT", "VPN", "WIRED", "WIRELESS"]}})]


class OtherLocalClientAccessDetails(ApiModel):
    """A variant of `LocalClientAccessDetails` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEFAULT", "GUEST"]}})]


class OtherLocalClientAccessOverview(ApiModel):
    """A variant of `LocalClientAccessOverview` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEFAULT", "GUEST"]}})]


class OtherTeleportClientAccessDetails(ApiModel):
    """A variant of `TeleportClientAccessDetails` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEFAULT"]}})]


class OtherTeleportClientAccessOverview(ApiModel):
    """A variant of `TeleportClientAccessOverview` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEFAULT"]}})]


class OtherVpnClientAccessDetails(ApiModel):
    """A variant of `VpnClientAccessDetails` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEFAULT"]}})]


class OtherVpnClientAccessOverview(ApiModel):
    """A variant of `VpnClientAccessOverview` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEFAULT"]}})]


type TeleportClientAccessDetails = Annotated[
    Annotated[DefaultClientAccessDetails, Tag("DefaultClientAccessDetails")]
    | Annotated[OtherTeleportClientAccessDetails, Tag("OtherTeleportClientAccessDetails")],
    Discriminator(
        tag_of("type", "type", {"DEFAULT": "DefaultClientAccessDetails"}, "OtherTeleportClientAccessDetails")
    ),
]
"""Represents the type of network access and/or any applicable authorization status the client is using.

- **Wired clients** may have direct access without additional authorization.
- **Wireless clients** can be connected via a protected network or an open network
  that may require additional authorization (e.g., a guest portal).
- **VPN clients** may have different authorization mechanisms.

Currently, the only two supported access types are `GUEST` (used for wired and wireless guest clients)
and `DEFAULT` (a placeholder, which might be refined in the future releases, used for all other clients).

Filtering is possible by `access.type`, for example `access.type.eq('GUEST')` to list guest clients: one of its variants, by `type`; `OtherTeleportClientAccessDetails` for one siteline doesn't know."""


type TeleportClientAccessOverview = Annotated[
    Annotated[DefaultClientAccessOverview, Tag("DefaultClientAccessOverview")]
    | Annotated[OtherTeleportClientAccessOverview, Tag("OtherTeleportClientAccessOverview")],
    Discriminator(
        tag_of("type", "type", {"DEFAULT": "DefaultClientAccessOverview"}, "OtherTeleportClientAccessOverview")
    ),
]
"""Represents the type of network access and/or any applicable authorization status the client is using.

- **Wired clients** may have direct access without additional authorization.
- **Wireless clients** can be connected via a protected network or an open network
  that may require additional authorization (e.g., a guest portal).
- **VPN clients** may have different authorization mechanisms.

Currently, the only two supported access types are `GUEST` (used for wired and wireless guest clients)
and `DEFAULT` (a placeholder, which might be refined in the future releases, used for all other clients).

Filtering is possible by `access.type`, for example `access.type.eq('GUEST')` to list guest clients: one of its variants, by `type`; `OtherTeleportClientAccessOverview` for one siteline doesn't know."""


class TeleportClientConnectionDetails(ApiModel):
    """Teleport client connection details"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TELEPORT"] = "TELEPORT"
    access: TeleportClientAccessDetails
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    name: str


class TeleportClientConnectionOverview(ApiModel):
    """Teleport client connection overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TELEPORT"] = "TELEPORT"
    access: TeleportClientAccessOverview
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    name: str


type VpnClientAccessDetails = Annotated[
    Annotated[DefaultClientAccessDetails, Tag("DefaultClientAccessDetails")]
    | Annotated[OtherVpnClientAccessDetails, Tag("OtherVpnClientAccessDetails")],
    Discriminator(tag_of("type", "type", {"DEFAULT": "DefaultClientAccessDetails"}, "OtherVpnClientAccessDetails")),
]
"""Represents the type of network access and/or any applicable authorization status the client is using.

- **Wired clients** may have direct access without additional authorization.
- **Wireless clients** can be connected via a protected network or an open network
  that may require additional authorization (e.g., a guest portal).
- **VPN clients** may have different authorization mechanisms.

Currently, the only two supported access types are `GUEST` (used for wired and wireless guest clients)
and `DEFAULT` (a placeholder, which might be refined in the future releases, used for all other clients).

Filtering is possible by `access.type`, for example `access.type.eq('GUEST')` to list guest clients: one of its variants, by `type`; `OtherVpnClientAccessDetails` for one siteline doesn't know."""


type VpnClientAccessOverview = Annotated[
    Annotated[DefaultClientAccessOverview, Tag("DefaultClientAccessOverview")]
    | Annotated[OtherVpnClientAccessOverview, Tag("OtherVpnClientAccessOverview")],
    Discriminator(tag_of("type", "type", {"DEFAULT": "DefaultClientAccessOverview"}, "OtherVpnClientAccessOverview")),
]
"""Represents the type of network access and/or any applicable authorization status the client is using.

- **Wired clients** may have direct access without additional authorization.
- **Wireless clients** can be connected via a protected network or an open network
  that may require additional authorization (e.g., a guest portal).
- **VPN clients** may have different authorization mechanisms.

Currently, the only two supported access types are `GUEST` (used for wired and wireless guest clients)
and `DEFAULT` (a placeholder, which might be refined in the future releases, used for all other clients).

Filtering is possible by `access.type`, for example `access.type.eq('GUEST')` to list guest clients: one of its variants, by `type`; `OtherVpnClientAccessOverview` for one siteline doesn't know."""


class VpnClientConnectionDetails(ApiModel):
    """VPN client connection details"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["VPN"] = "VPN"
    access: VpnClientAccessDetails
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    name: str


class VpnClientConnectionOverview(ApiModel):
    """VPN client connection overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["VPN"] = "VPN"
    access: VpnClientAccessOverview
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    name: str


class WiredClientDetails(ApiModel):
    """Wired client details"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WIRED"] = "WIRED"
    access: LocalClientAccessDetails
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    mac_address: Annotated[str, Field(alias="macAddress")]
    name: str
    uplink_device_id: Annotated[UUID, Field(alias="uplinkDeviceId")]


class WiredClientOverview(ApiModel):
    """Wired client overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WIRED"] = "WIRED"
    access: LocalClientAccessOverview
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    mac_address: Annotated[str, Field(alias="macAddress")]
    name: str
    uplink_device_id: Annotated[UUID, Field(alias="uplinkDeviceId")]


class WirelessClientDetails(ApiModel):
    """Wireless client details"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WIRELESS"] = "WIRELESS"
    access: LocalClientAccessDetails
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    mac_address: Annotated[str, Field(alias="macAddress")]
    name: str
    uplink_device_id: Annotated[UUID, Field(alias="uplinkDeviceId")]


class WirelessClientOverview(ApiModel):
    """Wireless client overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WIRELESS"] = "WIRELESS"
    access: LocalClientAccessOverview
    connected_at: Annotated[datetime | None, Field(alias="connectedAt")] = None
    id: UUID
    ip_address: Annotated[str | None, Field(alias="ipAddress")] = None
    mac_address: Annotated[str, Field(alias="macAddress")]
    name: str
    uplink_device_id: Annotated[UUID, Field(alias="uplinkDeviceId")]
