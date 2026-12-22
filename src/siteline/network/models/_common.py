# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models used by more than one area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of

__all__ = [
    "DerivedEntityMetadata",
    "EntityMetadata",
    "GuestAuthorizationDetails",
    "GuestAuthorizationUsageDetails",
    "IntegrationDerivedSiteToSiteTunnelMetadata",
    "NumberPortMatching",
    "NumberRangePortMatching",
    "OrchestratedEntityMetadata",
    "OtherEntityMetadata",
    "OtherPortMatching",
    "OtherSiteToSiteVpnTunnelMetadata",
    "OtherUserDefinedOrDerivedEntityMetadata",
    "OtherUserOrDerivedOrOrchestratedEntityMetadata",
    "OtherUserOrOrchestratedEntityMetadata",
    "OtherUserOrSystemDefinedEntityMetadata",
    "OtherUserOrSystemDefinedOrDerivedEntityMetadata",
    "OtherUserOrSystemDefinedOrOrchestratedEntityMetadata",
    "PortMatching",
    "SiteToSiteVpnTunnelMetadata",
    "SystemDefinedEntityMetadata",
    "UserDefinedEntityMetadata",
    "UserDefinedOrDerivedEntityMetadata",
    "UserOrDerivedOrOrchestratedEntityMetadata",
    "UserOrOrchestratedEntityMetadata",
    "UserOrSystemDefinedEntityMetadata",
    "UserOrSystemDefinedOrDerivedEntityMetadata",
    "UserOrSystemDefinedOrOrchestratedEntityMetadata",
]


class DerivedEntityMetadata(ApiModel):
    """Derived entity metadata"""

    _tags: ClassVar[tuple[str, ...]] = ("origin",)

    origin: Literal["DERIVED"] = "DERIVED"


type EntityMetadata = Annotated[
    Annotated[DerivedEntityMetadata, Tag("DerivedEntityMetadata")]
    | Annotated[OrchestratedEntityMetadata, Tag("OrchestratedEntityMetadata")]
    | Annotated[SystemDefinedEntityMetadata, Tag("SystemDefinedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[OtherEntityMetadata, Tag("OtherEntityMetadata")],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {
                "DERIVED": "DerivedEntityMetadata",
                "ORCHESTRATED": "OrchestratedEntityMetadata",
                "SYSTEM_DEFINED": "SystemDefinedEntityMetadata",
                "USER_DEFINED": "UserDefinedEntityMetadata",
            },
            "OtherEntityMetadata",
        )
    ),
]
"""Entity metadata: one of its variants, by `origin`; `OtherEntityMetadata` for one siteline doesn't know."""


class GuestAuthorizationDetails(ApiModel):
    """Guest authorization details"""

    authorization_method: Annotated[
        Literal["VOUCHER", "API", "OTHER"] | str,
        Field(alias="authorizationMethod", description="Guest authorization method (API, Voucher etc)"),
    ]
    authorized_at: Annotated[
        datetime, Field(alias="authorizedAt", description="Timestamp when the guest has been authorized")
    ]
    data_usage_limit_mbytes: Annotated[
        int | None, Field(alias="dataUsageLimitMBytes", description="(Optional) data usage limit in megabytes")
    ] = None
    expires_at: Annotated[
        datetime, Field(alias="expiresAt", description="Timestamp when the guest will get automatically unauthorized")
    ]
    rx_rate_limit_kbps: Annotated[
        int | None, Field(alias="rxRateLimitKbps", description="(Optional) download rate limit in kilobits per second")
    ] = None
    tx_rate_limit_kbps: Annotated[
        int | None, Field(alias="txRateLimitKbps", description="(Optional) upload rate limit in kilobits per second")
    ] = None
    usage: GuestAuthorizationUsageDetails | None = None
    voucher_id: Annotated[
        UUID | None,
        Field(alias="voucherId", description="(Optional) ID of the Hotspot voucher the guest signed in with"),
    ] = None


class GuestAuthorizationUsageDetails(ApiModel):
    """Guest authorization usage details"""

    bytes_: Annotated[int, Field(alias="bytes")]
    duration_sec: Annotated[int, Field(alias="durationSec")]
    rx_bytes: Annotated[int, Field(alias="rxBytes")]
    tx_bytes: Annotated[int, Field(alias="txBytes")]


class IntegrationDerivedSiteToSiteTunnelMetadata(ApiModel):
    """Integration derived site to site tunnel metadata"""

    _tags: ClassVar[tuple[str, ...]] = ("origin",)

    origin: Literal["DERIVED"] = "DERIVED"
    source: Literal["SDWAN"] | str


class NumberPortMatching(ApiModel):
    """Number port matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORT_NUMBER"] = "PORT_NUMBER"
    value: Annotated[int, Field(description="Port number")]


class NumberRangePortMatching(ApiModel):
    """Number range port matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORT_NUMBER_RANGE"] = "PORT_NUMBER_RANGE"
    start: Annotated[int, Field(description="Start port number")]
    stop: Annotated[int, Field(description="Stop port number")]


class OrchestratedEntityMetadata(ApiModel):
    """Orchestrated entity metadata"""

    _tags: ClassVar[tuple[str, ...]] = ("origin",)

    origin: Literal["ORCHESTRATED"] = "ORCHESTRATED"


class OtherEntityMetadata(ApiModel):
    """A variant of `EntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[
        str, Field(json_schema_extra={"not": {"enum": ["DERIVED", "ORCHESTRATED", "SYSTEM_DEFINED", "USER_DEFINED"]}})
    ]


class OtherPortMatching(ApiModel):
    """A variant of `PortMatching` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["PORT_NUMBER", "PORT_NUMBER_RANGE"]}})]


class OtherSiteToSiteVpnTunnelMetadata(ApiModel):
    """A variant of `SiteToSiteVpnTunnelMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DERIVED", "USER_DEFINED"]}})]


class OtherUserDefinedOrDerivedEntityMetadata(ApiModel):
    """A variant of `UserDefinedOrDerivedEntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DERIVED", "USER_DEFINED"]}})]


class OtherUserOrDerivedOrOrchestratedEntityMetadata(ApiModel):
    """A variant of `UserOrDerivedOrOrchestratedEntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DERIVED", "ORCHESTRATED", "USER_DEFINED"]}})]


class OtherUserOrOrchestratedEntityMetadata(ApiModel):
    """A variant of `UserOrOrchestratedEntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[str, Field(json_schema_extra={"not": {"enum": ["ORCHESTRATED", "USER_DEFINED"]}})]


class OtherUserOrSystemDefinedEntityMetadata(ApiModel):
    """A variant of `UserOrSystemDefinedEntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[str, Field(json_schema_extra={"not": {"enum": ["SYSTEM_DEFINED", "USER_DEFINED"]}})]


class OtherUserOrSystemDefinedOrDerivedEntityMetadata(ApiModel):
    """A variant of `UserOrSystemDefinedOrDerivedEntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DERIVED", "SYSTEM_DEFINED", "USER_DEFINED"]}})]


class OtherUserOrSystemDefinedOrOrchestratedEntityMetadata(ApiModel):
    """A variant of `UserOrSystemDefinedOrOrchestratedEntityMetadata` siteline doesn't know yet: its common fields."""

    origin: Annotated[
        str, Field(json_schema_extra={"not": {"enum": ["ORCHESTRATED", "SYSTEM_DEFINED", "USER_DEFINED"]}})
    ]


type PortMatching = Annotated[
    Annotated[NumberPortMatching, Tag("NumberPortMatching")]
    | Annotated[NumberRangePortMatching, Tag("NumberRangePortMatching")]
    | Annotated[OtherPortMatching, Tag("OtherPortMatching")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"PORT_NUMBER": "NumberPortMatching", "PORT_NUMBER_RANGE": "NumberRangePortMatching"},
            "OtherPortMatching",
        )
    ),
]
"""Port matching: one of its variants, by `type`; `OtherPortMatching` for one siteline doesn't know."""


type SiteToSiteVpnTunnelMetadata = Annotated[
    Annotated[IntegrationDerivedSiteToSiteTunnelMetadata, Tag("IntegrationDerivedSiteToSiteTunnelMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[OtherSiteToSiteVpnTunnelMetadata, Tag("OtherSiteToSiteVpnTunnelMetadata")],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {"DERIVED": "IntegrationDerivedSiteToSiteTunnelMetadata", "USER_DEFINED": "UserDefinedEntityMetadata"},
            "OtherSiteToSiteVpnTunnelMetadata",
        )
    ),
]
"""Site to site VPN tunnel metadata: one of its variants, by `origin`; `OtherSiteToSiteVpnTunnelMetadata` for one siteline doesn't know."""


class SystemDefinedEntityMetadata(ApiModel):
    """System defined entity metadata"""

    _tags: ClassVar[tuple[str, ...]] = ("origin",)

    origin: Literal["SYSTEM_DEFINED"] = "SYSTEM_DEFINED"
    configurable: Annotated[bool | None, Field(description="Whether an admin can change it.")] = None


class UserDefinedEntityMetadata(ApiModel):
    """User defined entity metadata"""

    _tags: ClassVar[tuple[str, ...]] = ("origin",)

    origin: Literal["USER_DEFINED"] = "USER_DEFINED"


type UserDefinedOrDerivedEntityMetadata = Annotated[
    Annotated[DerivedEntityMetadata, Tag("DerivedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[OtherUserDefinedOrDerivedEntityMetadata, Tag("OtherUserDefinedOrDerivedEntityMetadata")],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {"DERIVED": "DerivedEntityMetadata", "USER_DEFINED": "UserDefinedEntityMetadata"},
            "OtherUserDefinedOrDerivedEntityMetadata",
        )
    ),
]
"""User defined or derived entity metadata: one of its variants, by `origin`; `OtherUserDefinedOrDerivedEntityMetadata` for one siteline doesn't know."""


type UserOrDerivedOrOrchestratedEntityMetadata = Annotated[
    Annotated[DerivedEntityMetadata, Tag("DerivedEntityMetadata")]
    | Annotated[OrchestratedEntityMetadata, Tag("OrchestratedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[OtherUserOrDerivedOrOrchestratedEntityMetadata, Tag("OtherUserOrDerivedOrOrchestratedEntityMetadata")],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {
                "DERIVED": "DerivedEntityMetadata",
                "ORCHESTRATED": "OrchestratedEntityMetadata",
                "USER_DEFINED": "UserDefinedEntityMetadata",
            },
            "OtherUserOrDerivedOrOrchestratedEntityMetadata",
        )
    ),
]
"""User or derived or orchestrated entity metadata: one of its variants, by `origin`; `OtherUserOrDerivedOrOrchestratedEntityMetadata` for one siteline doesn't know."""


type UserOrOrchestratedEntityMetadata = Annotated[
    Annotated[OrchestratedEntityMetadata, Tag("OrchestratedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[OtherUserOrOrchestratedEntityMetadata, Tag("OtherUserOrOrchestratedEntityMetadata")],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {"ORCHESTRATED": "OrchestratedEntityMetadata", "USER_DEFINED": "UserDefinedEntityMetadata"},
            "OtherUserOrOrchestratedEntityMetadata",
        )
    ),
]
"""User or orchestrated entity metadata: one of its variants, by `origin`; `OtherUserOrOrchestratedEntityMetadata` for one siteline doesn't know."""


type UserOrSystemDefinedEntityMetadata = Annotated[
    Annotated[SystemDefinedEntityMetadata, Tag("SystemDefinedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[OtherUserOrSystemDefinedEntityMetadata, Tag("OtherUserOrSystemDefinedEntityMetadata")],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {"SYSTEM_DEFINED": "SystemDefinedEntityMetadata", "USER_DEFINED": "UserDefinedEntityMetadata"},
            "OtherUserOrSystemDefinedEntityMetadata",
        )
    ),
]
"""User or system defined entity metadata: one of its variants, by `origin`; `OtherUserOrSystemDefinedEntityMetadata` for one siteline doesn't know."""


type UserOrSystemDefinedOrDerivedEntityMetadata = Annotated[
    Annotated[DerivedEntityMetadata, Tag("DerivedEntityMetadata")]
    | Annotated[SystemDefinedEntityMetadata, Tag("SystemDefinedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[
        OtherUserOrSystemDefinedOrDerivedEntityMetadata, Tag("OtherUserOrSystemDefinedOrDerivedEntityMetadata")
    ],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {
                "DERIVED": "DerivedEntityMetadata",
                "SYSTEM_DEFINED": "SystemDefinedEntityMetadata",
                "USER_DEFINED": "UserDefinedEntityMetadata",
            },
            "OtherUserOrSystemDefinedOrDerivedEntityMetadata",
        )
    ),
]
"""User or system defined or derived entity metadata: one of its variants, by `origin`; `OtherUserOrSystemDefinedOrDerivedEntityMetadata` for one siteline doesn't know."""


type UserOrSystemDefinedOrOrchestratedEntityMetadata = Annotated[
    Annotated[OrchestratedEntityMetadata, Tag("OrchestratedEntityMetadata")]
    | Annotated[SystemDefinedEntityMetadata, Tag("SystemDefinedEntityMetadata")]
    | Annotated[UserDefinedEntityMetadata, Tag("UserDefinedEntityMetadata")]
    | Annotated[
        OtherUserOrSystemDefinedOrOrchestratedEntityMetadata,
        Tag("OtherUserOrSystemDefinedOrOrchestratedEntityMetadata"),
    ],
    Discriminator(
        tag_of(
            "origin",
            "origin",
            {
                "ORCHESTRATED": "OrchestratedEntityMetadata",
                "SYSTEM_DEFINED": "SystemDefinedEntityMetadata",
                "USER_DEFINED": "UserDefinedEntityMetadata",
            },
            "OtherUserOrSystemDefinedOrOrchestratedEntityMetadata",
        )
    ),
]
"""User or system defined or orchestrated entity metadata: one of its variants, by `origin`; `OtherUserOrSystemDefinedOrOrchestratedEntityMetadata` for one siteline doesn't know."""
