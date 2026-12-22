# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `traffic_lists` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import PortMatching

__all__ = [
    "AddressIpv4Matching",
    "AddressIpv6Matching",
    "AddressRangeIpv4Matching",
    "IpV4TrafficMatchingList",
    "IpV4TrafficMatchingListCreateUpdate",
    "IpV6TrafficMatchingList",
    "IpV6TrafficMatchingListCreateUpdate",
    "Ipv4Matching",
    "Ipv6Matching",
    "OtherIpv4Matching",
    "OtherIpv6Matching",
    "OtherTrafficMatchingList",
    "OtherTrafficMatchingListCreateUpdate",
    "PortTrafficMatchingList",
    "PortTrafficMatchingListCreateUpdate",
    "SubnetIpv4Matching",
    "SubnetIpv6Matching",
    "TrafficMatchingList",
    "TrafficMatchingListCreateUpdate",
]


class AddressIpv4Matching(ApiModel):
    """Address IPv4 matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS"] = "IP_ADDRESS"
    value: Annotated[str, Field(description="IPv4 address")]


class AddressIpv6Matching(ApiModel):
    """Address IPv6 matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS"] = "IP_ADDRESS"
    value: Annotated[str, Field(description="IPv6 address")]


class AddressRangeIpv4Matching(ApiModel):
    """Address range IPv4 matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS_RANGE"] = "IP_ADDRESS_RANGE"
    start: Annotated[str, Field(description="IPv4 start address")]
    stop: Annotated[str, Field(description="IPv4 stop address")]


class IpV4TrafficMatchingList(ApiModel):
    """IPv4 traffic matching list"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV4_ADDRESSES"] = "IPV4_ADDRESSES"
    id: UUID
    items: list[Ipv4Matching]
    name: str


class IpV4TrafficMatchingListCreateUpdate(ApiModel):
    """IPv4 traffic matching list create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV4_ADDRESSES"] = "IPV4_ADDRESSES"
    items: list[Ipv4Matching]
    name: str


class IpV6TrafficMatchingList(ApiModel):
    """IPv6 traffic matching list"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV6_ADDRESSES"] = "IPV6_ADDRESSES"
    id: UUID
    items: list[Ipv6Matching]
    name: str


class IpV6TrafficMatchingListCreateUpdate(ApiModel):
    """IPv6 traffic matching list create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV6_ADDRESSES"] = "IPV6_ADDRESSES"
    items: list[Ipv6Matching]
    name: str


type Ipv4Matching = Annotated[
    Annotated[AddressIpv4Matching, Tag("AddressIpv4Matching")]
    | Annotated[AddressRangeIpv4Matching, Tag("AddressRangeIpv4Matching")]
    | Annotated[SubnetIpv4Matching, Tag("SubnetIpv4Matching")]
    | Annotated[OtherIpv4Matching, Tag("OtherIpv4Matching")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IP_ADDRESS": "AddressIpv4Matching",
                "IP_ADDRESS_RANGE": "AddressRangeIpv4Matching",
                "SUBNET": "SubnetIpv4Matching",
            },
            "OtherIpv4Matching",
        )
    ),
]
"""IPv4 matching: one of its variants, by `type`; `OtherIpv4Matching` for one siteline doesn't know."""


type Ipv6Matching = Annotated[
    Annotated[AddressIpv6Matching, Tag("AddressIpv6Matching")]
    | Annotated[SubnetIpv6Matching, Tag("SubnetIpv6Matching")]
    | Annotated[OtherIpv6Matching, Tag("OtherIpv6Matching")],
    Discriminator(
        tag_of(
            "type", "type", {"IP_ADDRESS": "AddressIpv6Matching", "SUBNET": "SubnetIpv6Matching"}, "OtherIpv6Matching"
        )
    ),
]
"""IPv6 matching: one of its variants, by `type`; `OtherIpv6Matching` for one siteline doesn't know."""


class OtherIpv4Matching(ApiModel):
    """A variant of `Ipv4Matching` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IP_ADDRESS", "IP_ADDRESS_RANGE", "SUBNET"]}})]


class OtherIpv6Matching(ApiModel):
    """A variant of `Ipv6Matching` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IP_ADDRESS", "SUBNET"]}})]


class OtherTrafficMatchingList(ApiModel):
    """A variant of `TrafficMatchingList` siteline doesn't know yet: its common fields."""

    id: UUID
    name: str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IPV4_ADDRESSES", "IPV6_ADDRESSES", "PORTS"]}})]


class OtherTrafficMatchingListCreateUpdate(ApiModel):
    """A variant of `TrafficMatchingListCreateUpdate` siteline doesn't know yet: its common fields."""

    name: str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IPV4_ADDRESSES", "IPV6_ADDRESSES", "PORTS"]}})]


class PortTrafficMatchingList(ApiModel):
    """Port traffic matching list"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORTS"] = "PORTS"
    id: UUID
    items: list[PortMatching]
    name: str


class PortTrafficMatchingListCreateUpdate(ApiModel):
    """Port traffic matching list create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORTS"] = "PORTS"
    items: list[PortMatching]
    name: str


class SubnetIpv4Matching(ApiModel):
    """Subnet IPv4 matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SUBNET"] = "SUBNET"
    value: Annotated[str, Field(description="IPv4 subnet in CIDR notation")]


class SubnetIpv6Matching(ApiModel):
    """Subnet IPv6 matching"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SUBNET"] = "SUBNET"
    value: Annotated[str, Field(description="IPv6 subnet in CIDR notation")]


type TrafficMatchingList = Annotated[
    Annotated[IpV4TrafficMatchingList, Tag("IpV4TrafficMatchingList")]
    | Annotated[IpV6TrafficMatchingList, Tag("IpV6TrafficMatchingList")]
    | Annotated[PortTrafficMatchingList, Tag("PortTrafficMatchingList")]
    | Annotated[OtherTrafficMatchingList, Tag("OtherTrafficMatchingList")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IPV4_ADDRESSES": "IpV4TrafficMatchingList",
                "IPV6_ADDRESSES": "IpV6TrafficMatchingList",
                "PORTS": "PortTrafficMatchingList",
            },
            "OtherTrafficMatchingList",
        )
    ),
]
"""Traffic matching list: one of its variants, by `type`; `OtherTrafficMatchingList` for one siteline doesn't know."""


type TrafficMatchingListCreateUpdate = Annotated[
    Annotated[IpV4TrafficMatchingListCreateUpdate, Tag("IpV4TrafficMatchingListCreateUpdate")]
    | Annotated[IpV6TrafficMatchingListCreateUpdate, Tag("IpV6TrafficMatchingListCreateUpdate")]
    | Annotated[PortTrafficMatchingListCreateUpdate, Tag("PortTrafficMatchingListCreateUpdate")]
    | Annotated[OtherTrafficMatchingListCreateUpdate, Tag("OtherTrafficMatchingListCreateUpdate")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IPV4_ADDRESSES": "IpV4TrafficMatchingListCreateUpdate",
                "IPV6_ADDRESSES": "IpV6TrafficMatchingListCreateUpdate",
                "PORTS": "PortTrafficMatchingListCreateUpdate",
            },
            "OtherTrafficMatchingListCreateUpdate",
        )
    ),
]
"""Traffic matching list create update: one of its variants, by `type`; `OtherTrafficMatchingListCreateUpdate` for one siteline doesn't know."""
