# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `vpn` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import SiteToSiteVpnTunnelMetadata, UserDefinedOrDerivedEntityMetadata

__all__ = [
    "L2tpServerOverview",
    "OpenVpnServerOverview",
    "OtherSiteToSiteVpnTunnelOverview",
    "OtherVpnServerOverview",
    "PptpServerOverview",
    "SiteToSiteIpsecTunnelOverview",
    "SiteToSiteOpenVpnTunnelOverview",
    "SiteToSiteVpnTunnelOverview",
    "SiteToSiteWireguardTunnelOverview",
    "UidVpnServerOverview",
    "VpnServerOverview",
    "WireguardServerOverview",
]


class L2tpServerOverview(ApiModel):
    """L2TP server overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["L2TP"] = "L2TP"
    enabled: bool
    id: UUID
    metadata: UserDefinedOrDerivedEntityMetadata
    name: str


class OpenVpnServerOverview(ApiModel):
    """Open VPN server overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["OPENVPN"] = "OPENVPN"
    enabled: bool
    id: UUID
    metadata: UserDefinedOrDerivedEntityMetadata
    name: str


class OtherSiteToSiteVpnTunnelOverview(ApiModel):
    """A variant of `SiteToSiteVpnTunnelOverview` siteline doesn't know yet: its common fields."""

    id: UUID
    metadata: SiteToSiteVpnTunnelMetadata
    name: str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IPSEC", "OPENVPN", "WIREGUARD"]}})]


class OtherVpnServerOverview(ApiModel):
    """A variant of `VpnServerOverview` siteline doesn't know yet: its common fields."""

    enabled: bool
    id: UUID
    metadata: UserDefinedOrDerivedEntityMetadata
    name: str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["L2TP", "OPENVPN", "PPTP", "UID", "WIREGUARD"]}})]


class PptpServerOverview(ApiModel):
    """Pptp server overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PPTP"] = "PPTP"
    enabled: bool
    id: UUID
    metadata: UserDefinedOrDerivedEntityMetadata
    name: str


class SiteToSiteIpsecTunnelOverview(ApiModel):
    """Site to site IPsec tunnel overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPSEC"] = "IPSEC"
    id: UUID
    metadata: SiteToSiteVpnTunnelMetadata
    name: str


class SiteToSiteOpenVpnTunnelOverview(ApiModel):
    """Site to site open VPN tunnel overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["OPENVPN"] = "OPENVPN"
    id: UUID
    metadata: SiteToSiteVpnTunnelMetadata
    name: str


type SiteToSiteVpnTunnelOverview = Annotated[
    Annotated[SiteToSiteIpsecTunnelOverview, Tag("SiteToSiteIpsecTunnelOverview")]
    | Annotated[SiteToSiteOpenVpnTunnelOverview, Tag("SiteToSiteOpenVpnTunnelOverview")]
    | Annotated[SiteToSiteWireguardTunnelOverview, Tag("SiteToSiteWireguardTunnelOverview")]
    | Annotated[OtherSiteToSiteVpnTunnelOverview, Tag("OtherSiteToSiteVpnTunnelOverview")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IPSEC": "SiteToSiteIpsecTunnelOverview",
                "OPENVPN": "SiteToSiteOpenVpnTunnelOverview",
                "WIREGUARD": "SiteToSiteWireguardTunnelOverview",
            },
            "OtherSiteToSiteVpnTunnelOverview",
        )
    ),
]
"""Site to site VPN tunnel overview: one of its variants, by `type`; `OtherSiteToSiteVpnTunnelOverview` for one siteline doesn't know."""


class SiteToSiteWireguardTunnelOverview(ApiModel):
    """Site to site wireguard tunnel overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WIREGUARD"] = "WIREGUARD"
    id: UUID
    metadata: SiteToSiteVpnTunnelMetadata
    name: str


class UidVpnServerOverview(ApiModel):
    """Uid VPN server overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["UID"] = "UID"
    enabled: bool
    id: UUID
    metadata: UserDefinedOrDerivedEntityMetadata
    name: str


type VpnServerOverview = Annotated[
    Annotated[L2tpServerOverview, Tag("L2tpServerOverview")]
    | Annotated[OpenVpnServerOverview, Tag("OpenVpnServerOverview")]
    | Annotated[PptpServerOverview, Tag("PptpServerOverview")]
    | Annotated[UidVpnServerOverview, Tag("UidVpnServerOverview")]
    | Annotated[WireguardServerOverview, Tag("WireguardServerOverview")]
    | Annotated[OtherVpnServerOverview, Tag("OtherVpnServerOverview")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "L2TP": "L2tpServerOverview",
                "OPENVPN": "OpenVpnServerOverview",
                "PPTP": "PptpServerOverview",
                "UID": "UidVpnServerOverview",
                "WIREGUARD": "WireguardServerOverview",
            },
            "OtherVpnServerOverview",
        )
    ),
]
"""VPN server overview: one of its variants, by `type`; `OtherVpnServerOverview` for one siteline doesn't know."""


class WireguardServerOverview(ApiModel):
    """Wireguard server overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WIREGUARD"] = "WIREGUARD"
    enabled: bool
    id: UUID
    metadata: UserDefinedOrDerivedEntityMetadata
    name: str
