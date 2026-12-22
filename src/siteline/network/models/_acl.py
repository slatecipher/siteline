# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `acl` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, Any, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import UserDefinedOrDerivedEntityMetadata

__all__ = [
    "AclRule",
    "AclRuleDeviceFilter",
    "AclRuleDevicesFilter",
    "AclRuleOrdering",
    "AclRuleUpdate",
    "IpAclRule",
    "IpAclRuleCreateUpdate",
    "IpAclRuleEndpoint",
    "IpAclRuleNetworkEndpointFilter",
    "IpAclRulePortEndpointFilter",
    "IpAclRuleSubnetEndpointFilter",
    "MacAclRule",
    "MacAclRuleCreateUpdate",
    "MacAclRuleEndpoint",
    "MacAclRuleMacAddressEndpointFilter",
    "OtherAclRule",
    "OtherAclRuleDeviceFilter",
    "OtherAclRuleUpdate",
    "OtherIpAclRuleEndpoint",
    "OtherMacAclRuleEndpoint",
]


type AclRule = Annotated[
    Annotated[IpAclRule, Tag("IpAclRule")]
    | Annotated[MacAclRule, Tag("MacAclRule")]
    | Annotated[OtherAclRule, Tag("OtherAclRule")],
    Discriminator(tag_of("type", "type", {"IPV4": "IpAclRule", "MAC": "MacAclRule"}, "OtherAclRule")),
]
"""ACL rule: one of its variants, by `type`; `OtherAclRule` for one siteline doesn't know."""


type AclRuleDeviceFilter = Annotated[
    Annotated[AclRuleDevicesFilter, Tag("AclRuleDevicesFilter")]
    | Annotated[OtherAclRuleDeviceFilter, Tag("OtherAclRuleDeviceFilter")],
    Discriminator(tag_of("type", "type", {"DEVICES": "AclRuleDevicesFilter"}, "OtherAclRuleDeviceFilter")),
]
"""ACL rule device filter: one of its variants, by `type`; `OtherAclRuleDeviceFilter` for one siteline doesn't know."""


class AclRuleDevicesFilter(ApiModel):
    """ACL rule devices filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DEVICES"] = "DEVICES"
    device_ids: Annotated[
        list[UUID],
        Field(
            alias="deviceIds",
            description="List of Switch capable device IDs to which the ACL rule will be provisioned.",
        ),
    ]


class AclRuleOrdering(ApiModel):
    """The order of the user-defined ACL rules, by ID. The first rule that matches decides."""

    ordered_acl_rule_ids: Annotated[list[UUID], Field(alias="orderedAclRuleIds")]


type AclRuleUpdate = Annotated[
    Annotated[IpAclRuleCreateUpdate, Tag("IpAclRuleCreateUpdate")]
    | Annotated[MacAclRuleCreateUpdate, Tag("MacAclRuleCreateUpdate")]
    | Annotated[OtherAclRuleUpdate, Tag("OtherAclRuleUpdate")],
    Discriminator(
        tag_of("type", "type", {"IPV4": "IpAclRuleCreateUpdate", "MAC": "MacAclRuleCreateUpdate"}, "OtherAclRuleUpdate")
    ),
]
"""ACL rule update: one of its variants, by `type`; `OtherAclRuleUpdate` for one siteline doesn't know."""


class IpAclRule(ApiModel):
    """IP ACL rule"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV4"] = "IPV4"
    action: Annotated[Literal["ALLOW", "BLOCK"] | str, Field(description="ACL rule action")]
    description: Annotated[str | None, Field(description="ACL rule description")] = None
    destination_filter: Annotated[
        Any | None, Field(alias="destinationFilter", description="Traffic destination filter")
    ] = None
    enabled: bool
    enforcing_device_filter: Annotated[
        AclRuleDeviceFilter | None,
        Field(
            alias="enforcingDeviceFilter",
            description="IDs of the Switch-capable devices used to enforce the ACL rule. When null, the rule will be provisioned to all switches on the site.",
        ),
    ] = None
    id: UUID
    index: Annotated[int, Field(description="ACL rule index. Lower index has higher priority")]
    metadata: Annotated[
        UserDefinedOrDerivedEntityMetadata, Field(description="Only user-defined rules can be deleted or modified")
    ]
    name: Annotated[str, Field(description="ACL rule name")]
    protocol_filter: Annotated[
        list[Literal["TCP", "UDP"] | str] | None,
        Field(
            alias="protocolFilter",
            description="Protocols this ACL rule will be applied to. When null, the rule will be applied to all protocols.",
        ),
    ] = None
    source_filter: Annotated[Any | None, Field(alias="sourceFilter", description="Traffic source filter")] = None


class IpAclRuleCreateUpdate(ApiModel):
    """IP ACL rule create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV4"] = "IPV4"
    action: Annotated[Literal["ALLOW", "BLOCK"] | str, Field(description="ACL rule action")]
    description: Annotated[str | None, Field(description="ACL rule description")] = None
    destination_filter: Annotated[
        IpAclRuleEndpoint | None, Field(alias="destinationFilter", description="Traffic destination filter")
    ] = None
    enabled: bool
    enforcing_device_filter: Annotated[
        AclRuleDeviceFilter | None,
        Field(
            alias="enforcingDeviceFilter",
            description="IDs of the Switch-capable devices used to enforce the ACL rule. When null, the rule will be provisioned to all switches on the site.",
        ),
    ] = None
    index: Annotated[
        int | None,
        Field(
            description="ACL rule index. This property is deprecated and has no effect. Use the dedicated ACL rule reordering endpoint.",
            deprecated=True,
        ),
    ] = None
    name: Annotated[str, Field(description="ACL rule name")]
    protocol_filter: Annotated[
        list[Literal["TCP", "UDP"] | str] | None,
        Field(
            alias="protocolFilter",
            description="Protocols this ACL rule will be applied to. When null, the rule will be applied to all protocols.",
        ),
    ] = None
    source_filter: Annotated[
        IpAclRuleEndpoint | None, Field(alias="sourceFilter", description="Traffic source filter")
    ] = None


type IpAclRuleEndpoint = Annotated[
    Annotated[IpAclRuleSubnetEndpointFilter, Tag("IpAclRuleSubnetEndpointFilter")]
    | Annotated[IpAclRuleNetworkEndpointFilter, Tag("IpAclRuleNetworkEndpointFilter")]
    | Annotated[IpAclRulePortEndpointFilter, Tag("IpAclRulePortEndpointFilter")]
    | Annotated[OtherIpAclRuleEndpoint, Tag("OtherIpAclRuleEndpoint")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IP_ADDRESSES_OR_SUBNETS": "IpAclRuleSubnetEndpointFilter",
                "NETWORKS": "IpAclRuleNetworkEndpointFilter",
                "PORTS": "IpAclRulePortEndpointFilter",
            },
            "OtherIpAclRuleEndpoint",
        )
    ),
]
"""IP ACL rule endpoint: one of its variants, by `type`; `OtherIpAclRuleEndpoint` for one siteline doesn't know."""


class IpAclRuleNetworkEndpointFilter(ApiModel):
    """IP ACL rule network endpoint filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NETWORKS"] = "NETWORKS"
    network_ids: Annotated[list[UUID], Field(alias="networkIds", description="Network IDs")]
    port_filter: Annotated[
        list[int] | None,
        Field(
            alias="portFilter",
            description="Ports this ACL rule will be applied to. If null, the rule will be applied to all ports.",
        ),
    ] = None


class IpAclRulePortEndpointFilter(ApiModel):
    """IP ACL rule port endpoint filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORTS"] = "PORTS"
    port_filter: Annotated[list[int], Field(alias="portFilter", description="Ports this ACL rule will be applied to.")]


class IpAclRuleSubnetEndpointFilter(ApiModel):
    """IP ACL rule subnet endpoint filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESSES_OR_SUBNETS"] = "IP_ADDRESSES_OR_SUBNETS"
    ip_addresses_or_subnets: Annotated[
        list[str], Field(alias="ipAddressesOrSubnets", description="IP addresses or subnets")
    ]
    port_filter: Annotated[
        list[int] | None,
        Field(
            alias="portFilter",
            description="Ports this ACL rule will be applied to. If null, all the rule will be applied to all ports.",
        ),
    ] = None


class MacAclRule(ApiModel):
    """MAC ACL rule"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MAC"] = "MAC"
    action: Annotated[Literal["ALLOW", "BLOCK"] | str, Field(description="ACL rule action")]
    description: Annotated[str | None, Field(description="ACL rule description")] = None
    destination_filter: Annotated[
        Any | None, Field(alias="destinationFilter", description="Traffic destination filter")
    ] = None
    enabled: bool
    enforcing_device_filter: Annotated[
        AclRuleDeviceFilter | None,
        Field(
            alias="enforcingDeviceFilter",
            description="IDs of the Switch-capable devices used to enforce the ACL rule. When null, the rule will be provisioned to all switches on the site.",
        ),
    ] = None
    id: UUID
    index: Annotated[int, Field(description="ACL rule index. Lower index has higher priority")]
    metadata: Annotated[
        UserDefinedOrDerivedEntityMetadata, Field(description="Only user-defined rules can be deleted or modified")
    ]
    name: Annotated[str, Field(description="ACL rule name")]
    network_id_filter: Annotated[
        UUID, Field(alias="networkIdFilter", description="Network ID to which this ACL rule applies")
    ]
    source_filter: Annotated[Any | None, Field(alias="sourceFilter", description="Traffic source filter")] = None


class MacAclRuleCreateUpdate(ApiModel):
    """MAC ACL rule create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MAC"] = "MAC"
    action: Annotated[Literal["ALLOW", "BLOCK"] | str, Field(description="ACL rule action")]
    description: Annotated[str | None, Field(description="ACL rule description")] = None
    destination_filter: Annotated[
        MacAclRuleEndpoint | None, Field(alias="destinationFilter", description="Traffic destination filter")
    ] = None
    enabled: bool
    enforcing_device_filter: Annotated[
        AclRuleDeviceFilter | None,
        Field(
            alias="enforcingDeviceFilter",
            description="IDs of the Switch-capable devices used to enforce the ACL rule. When null, the rule will be provisioned to all switches on the site.",
        ),
    ] = None
    index: Annotated[
        int | None,
        Field(
            description="ACL rule index. This property is deprecated and has no effect. Use the dedicated ACL rule reordering endpoint.",
            deprecated=True,
        ),
    ] = None
    name: Annotated[str, Field(description="ACL rule name")]
    network_id_filter: Annotated[
        UUID, Field(alias="networkIdFilter", description="Network ID to which this ACL rule applies")
    ]
    source_filter: Annotated[
        MacAclRuleEndpoint | None, Field(alias="sourceFilter", description="Traffic source filter")
    ] = None


type MacAclRuleEndpoint = Annotated[
    Annotated[MacAclRuleMacAddressEndpointFilter, Tag("MacAclRuleMacAddressEndpointFilter")]
    | Annotated[OtherMacAclRuleEndpoint, Tag("OtherMacAclRuleEndpoint")],
    Discriminator(
        tag_of("type", "type", {"MAC_ADDRESSES": "MacAclRuleMacAddressEndpointFilter"}, "OtherMacAclRuleEndpoint")
    ),
]
"""MAC ACL rule endpoint: one of its variants, by `type`; `OtherMacAclRuleEndpoint` for one siteline doesn't know."""


class MacAclRuleMacAddressEndpointFilter(ApiModel):
    """MAC ACL rule MAC address endpoint filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MAC_ADDRESSES"] = "MAC_ADDRESSES"
    mac_addresses: Annotated[
        list[str],
        Field(alias="macAddresses", description="Source/destination MAC addresses this ACL rule will apply to."),
    ]
    prefix_length: Annotated[
        int | None,
        Field(
            alias="prefixLength",
            description="MAC address prefix length. When null, full MAC address(-es) will be used.",
        ),
    ] = None


class OtherAclRule(ApiModel):
    """A variant of `AclRule` siteline doesn't know yet: its common fields."""

    action: Annotated[Literal["ALLOW", "BLOCK"] | str, Field(description="ACL rule action")]
    description: Annotated[str | None, Field(description="ACL rule description")] = None
    destination_filter: Annotated[
        Any | None, Field(alias="destinationFilter", description="Traffic destination filter")
    ] = None
    enabled: bool
    enforcing_device_filter: Annotated[
        AclRuleDeviceFilter | None,
        Field(
            alias="enforcingDeviceFilter",
            description="IDs of the Switch-capable devices used to enforce the ACL rule. When null, the rule will be provisioned to all switches on the site.",
        ),
    ] = None
    id: UUID
    index: Annotated[int, Field(description="ACL rule index. Lower index has higher priority")]
    metadata: Annotated[
        UserDefinedOrDerivedEntityMetadata, Field(description="Only user-defined rules can be deleted or modified")
    ]
    name: Annotated[str, Field(description="ACL rule name")]
    source_filter: Annotated[Any | None, Field(alias="sourceFilter", description="Traffic source filter")] = None
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IPV4", "MAC"]}})]


class OtherAclRuleDeviceFilter(ApiModel):
    """A variant of `AclRuleDeviceFilter` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEVICES"]}})]


class OtherAclRuleUpdate(ApiModel):
    """A variant of `AclRuleUpdate` siteline doesn't know yet: its common fields."""

    action: Annotated[Literal["ALLOW", "BLOCK"] | str, Field(description="ACL rule action")]
    description: Annotated[str | None, Field(description="ACL rule description")] = None
    destination_filter: Annotated[
        Any | None, Field(alias="destinationFilter", description="Traffic destination filter")
    ] = None
    enabled: bool
    enforcing_device_filter: Annotated[
        AclRuleDeviceFilter | None,
        Field(
            alias="enforcingDeviceFilter",
            description="IDs of the Switch-capable devices used to enforce the ACL rule. When null, the rule will be provisioned to all switches on the site.",
        ),
    ] = None
    index: Annotated[
        int | None,
        Field(
            description="ACL rule index. This property is deprecated and has no effect. Use the dedicated ACL rule reordering endpoint.",
            deprecated=True,
        ),
    ] = None
    name: Annotated[str, Field(description="ACL rule name")]
    source_filter: Annotated[Any | None, Field(alias="sourceFilter", description="Traffic source filter")] = None
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IPV4", "MAC"]}})]


class OtherIpAclRuleEndpoint(ApiModel):
    """A variant of `IpAclRuleEndpoint` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IP_ADDRESSES_OR_SUBNETS", "NETWORKS", "PORTS"]}})]


class OtherMacAclRuleEndpoint(ApiModel):
    """A variant of `MacAclRuleEndpoint` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["MAC_ADDRESSES"]}})]
