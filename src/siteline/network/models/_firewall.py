# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `firewall` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from datetime import date
from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import (
    PortMatching,
    UserOrSystemDefinedEntityMetadata,
    UserOrSystemDefinedOrDerivedEntityMetadata,
)

__all__ = [
    "FirewallPolicy",
    "FirewallPolicyAction",
    "FirewallPolicyActionAllow",
    "FirewallPolicyActionBlock",
    "FirewallPolicyActionReject",
    "FirewallPolicyApplicationCategoryFilter",
    "FirewallPolicyApplicationFilter",
    "FirewallPolicyCreateUpdate",
    "FirewallPolicyDestination",
    "FirewallPolicyDestinationApplicationCategoryFilter",
    "FirewallPolicyDestinationApplicationFilter",
    "FirewallPolicyDestinationDomainFilter",
    "FirewallPolicyDestinationIpAddressFilter",
    "FirewallPolicyDestinationIpv6IidFilter",
    "FirewallPolicyDestinationNetworkFilter",
    "FirewallPolicyDestinationPortFilter",
    "FirewallPolicyDestinationRegionFilter",
    "FirewallPolicyDestinationSiteToSiteVpnTunnelFilter",
    "FirewallPolicyDestinationTrafficFilter",
    "FirewallPolicyDestinationVpnServerFilter",
    "FirewallPolicyDomainFilter",
    "FirewallPolicyIpAddressFilter",
    "FirewallPolicyIpAddressTrafficMatchingListFilter",
    "FirewallPolicyIpMatchingIpAddress",
    "FirewallPolicyIpMatchingRange",
    "FirewallPolicyIpMatchingSubnet",
    "FirewallPolicyIpProtocolScope",
    "FirewallPolicyIpv4AndIpv6NamedProtocol",
    "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
    "FirewallPolicyIpv4AndIpv6NamedProtocolFilter",
    "FirewallPolicyIpv4AndIpv6Protocol",
    "FirewallPolicyIpv4AndIpv6ProtocolNumber",
    "FirewallPolicyIpv4AndIpv6ProtocolPreset",
    "FirewallPolicyIpv4AndIpv6ProtocolPresetFilter",
    "FirewallPolicyIpv4AndIpv6ProtocolPresetTcpUdp",
    "FirewallPolicyIpv4AndIpv6ProtocolScope",
    "FirewallPolicyIpv4NamedProtocol",
    "FirewallPolicyIpv4NamedProtocolDefault",
    "FirewallPolicyIpv4NamedProtocolFilter",
    "FirewallPolicyIpv4NamedProtocolIcmp",
    "FirewallPolicyIpv4Protocol",
    "FirewallPolicyIpv4ProtocolNumber",
    "FirewallPolicyIpv4ProtocolPreset",
    "FirewallPolicyIpv4ProtocolPresetFilter",
    "FirewallPolicyIpv4ProtocolPresetTcpUdp",
    "FirewallPolicyIpv4ProtocolScope",
    "FirewallPolicyIpv6InterfaceIdentifierFilter",
    "FirewallPolicyIpv6NamedProtocol",
    "FirewallPolicyIpv6NamedProtocolDefault",
    "FirewallPolicyIpv6NamedProtocolFilter",
    "FirewallPolicyIpv6NamedProtocolIcmpv6",
    "FirewallPolicyIpv6Protocol",
    "FirewallPolicyIpv6ProtocolPreset",
    "FirewallPolicyIpv6ProtocolPresetFilter",
    "FirewallPolicyIpv6ProtocolPresetTcpUdp",
    "FirewallPolicyIpv6ProtocolScope",
    "FirewallPolicyMacAddressFilter",
    "FirewallPolicyNetworkFilter",
    "FirewallPolicyOrdering",
    "FirewallPolicyPatch",
    "FirewallPolicyPortFilter",
    "FirewallPolicyPortReferenceFilter",
    "FirewallPolicyPortValueFilter",
    "FirewallPolicyRegionFilter",
    "FirewallPolicySiteToSiteVpnTunnelFilter",
    "FirewallPolicySource",
    "FirewallPolicySourceDomainFilter",
    "FirewallPolicySourceIpAddressFilter",
    "FirewallPolicySourceIpv6IidFilter",
    "FirewallPolicySourceMacAddressFilter",
    "FirewallPolicySourceNetworkFilter",
    "FirewallPolicySourcePortFilter",
    "FirewallPolicySourceRegionFilter",
    "FirewallPolicySourceSiteToSiteVpnTunnelFilter",
    "FirewallPolicySourceTrafficFilter",
    "FirewallPolicySourceVpnServerFilter",
    "FirewallPolicySpecificDomainFilter",
    "FirewallPolicySpecificIpAddressFilter",
    "FirewallPolicyVpnServerFilter",
    "FirewallSchedule",
    "FirewallScheduleCustom",
    "FirewallScheduleEveryDay",
    "FirewallScheduleEveryWeek",
    "FirewallScheduleOneTimeOnly",
    "FirewallScheduleTime",
    "FirewallZone",
    "FirewallZoneCreateUpdate",
    "IpMatching",
    "OrderedFirewallPolicyIds",
    "OtherFirewallPolicyAction",
    "OtherFirewallPolicyDestinationTrafficFilter",
    "OtherFirewallPolicyDomainFilter",
    "OtherFirewallPolicyIpAddressFilter",
    "OtherFirewallPolicyIpProtocolScope",
    "OtherFirewallPolicyIpv4AndIpv6NamedProtocol",
    "OtherFirewallPolicyIpv4AndIpv6Protocol",
    "OtherFirewallPolicyIpv4AndIpv6ProtocolPreset",
    "OtherFirewallPolicyIpv4NamedProtocol",
    "OtherFirewallPolicyIpv4Protocol",
    "OtherFirewallPolicyIpv4ProtocolPreset",
    "OtherFirewallPolicyIpv6NamedProtocol",
    "OtherFirewallPolicyIpv6Protocol",
    "OtherFirewallPolicyIpv6ProtocolPreset",
    "OtherFirewallPolicyPortFilter",
    "OtherFirewallPolicySourceTrafficFilter",
    "OtherFirewallSchedule",
    "OtherIpMatching",
]


class FirewallPolicy(ApiModel):
    """Firewall policy"""

    action: FirewallPolicyAction
    connection_state_filter: Annotated[
        list[Literal["NEW", "INVALID", "ESTABLISHED", "RELATED"] | str] | None,
        Field(
            alias="connectionStateFilter",
            description="Match on firewall connection state. If null, matches all connection states.",
        ),
    ] = None
    description: str | None = None
    destination: FirewallPolicyDestination
    enabled: bool
    id: UUID
    index: int
    ip_protocol_scope: Annotated[FirewallPolicyIpProtocolScope, Field(alias="ipProtocolScope")]
    ipsec_filter: Annotated[
        Literal["MATCH_ENCRYPTED", "MATCH_NOT_ENCRYPTED"] | str | None,
        Field(
            alias="ipsecFilter",
            description="Match on traffic encrypted, or not encrypted by IPsec. If null, matches all traffic.",
        ),
    ] = None
    logging_enabled: Annotated[
        bool,
        Field(
            alias="loggingEnabled",
            description="Generate syslog entries when traffic is matched. Such entries are sent to a remote syslog server.",
        ),
    ]
    metadata: UserOrSystemDefinedOrDerivedEntityMetadata
    name: str
    report_flow_enabled: Annotated[
        bool,
        Field(
            alias="reportFlowEnabled",
            description="Report traffic matched by this policy in Insights Flows. Always false for the predefined Allow Return Traffic policies and the predefined policies allowing only multicast or IPv6 neighbor discovery traffic, which are never reported.",
        ),
    ]
    schedule: FirewallSchedule | None = None
    source: FirewallPolicySource


type FirewallPolicyAction = Annotated[
    Annotated[FirewallPolicyActionAllow, Tag("FirewallPolicyActionAllow")]
    | Annotated[FirewallPolicyActionBlock, Tag("FirewallPolicyActionBlock")]
    | Annotated[FirewallPolicyActionReject, Tag("FirewallPolicyActionReject")]
    | Annotated[OtherFirewallPolicyAction, Tag("OtherFirewallPolicyAction")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "ALLOW": "FirewallPolicyActionAllow",
                "BLOCK": "FirewallPolicyActionBlock",
                "REJECT": "FirewallPolicyActionReject",
            },
            "OtherFirewallPolicyAction",
        )
    ),
]
"""Defines action for matched traffic: one of its variants, by `type`; `OtherFirewallPolicyAction` for one siteline doesn't know."""


class FirewallPolicyActionAllow(ApiModel):
    """Firewall policy action allow"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["ALLOW"] = "ALLOW"
    allow_return_traffic: Annotated[
        bool,
        Field(
            alias="allowReturnTraffic",
            description="Creates a derived policy for the mirrored firewall zone pair to automatically allow the return traffic.",
        ),
    ]


class FirewallPolicyActionBlock(ApiModel):
    """Firewall policy action block"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["BLOCK"] = "BLOCK"


class FirewallPolicyActionReject(ApiModel):
    """Firewall policy action reject"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["REJECT"] = "REJECT"


class FirewallPolicyApplicationCategoryFilter(ApiModel):
    """Firewall policy application category filter"""

    application_category_ids: Annotated[
        list[int], Field(alias="applicationCategoryIds", description="Array of DPI Category IDs to match.")
    ]


class FirewallPolicyApplicationFilter(ApiModel):
    """Firewall policy application filter"""

    application_ids: Annotated[
        list[int], Field(alias="applicationIds", description="Array of DPI Application IDs to match.")
    ]


class FirewallPolicyCreateUpdate(ApiModel):
    """A firewall policy's settings: its source and destination zones, action, matching and schedule."""

    action: FirewallPolicyAction
    connection_state_filter: Annotated[
        list[Literal["NEW", "INVALID", "ESTABLISHED", "RELATED"] | str] | None,
        Field(
            alias="connectionStateFilter",
            description="Match on firewall connection state. If null, matches all connection states.",
        ),
    ] = None
    description: str | None = None
    destination: FirewallPolicyDestination
    enabled: bool
    ip_protocol_scope: Annotated[FirewallPolicyIpProtocolScope, Field(alias="ipProtocolScope")]
    ipsec_filter: Annotated[
        Literal["MATCH_ENCRYPTED", "MATCH_NOT_ENCRYPTED"] | str | None,
        Field(
            alias="ipsecFilter",
            description="Match on traffic encrypted, or not encrypted by IPsec. If null, matches all traffic.",
        ),
    ] = None
    logging_enabled: Annotated[
        bool,
        Field(
            alias="loggingEnabled",
            description="Generate syslog entries when traffic is matched. Such entries are sent to a remote syslog server.",
        ),
    ]
    name: str
    report_flow_enabled: Annotated[
        bool | None,
        Field(
            alias="reportFlowEnabled",
            description="Report traffic matched by this policy in Insights Flows. Defaults to true when omitted.",
        ),
    ] = None
    schedule: FirewallSchedule | None = None
    source: FirewallPolicySource


class FirewallPolicyDestination(ApiModel):
    """Firewall policy destination"""

    traffic_filter: Annotated[FirewallPolicyDestinationTrafficFilter | None, Field(alias="trafficFilter")] = None
    zone_id: Annotated[
        UUID, Field(alias="zoneId", description="ID of the firewall zone to which the matched traffic is destined.")
    ]


class FirewallPolicyDestinationApplicationCategoryFilter(ApiModel):
    """Firewall policy destination application category filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["APPLICATION_CATEGORY"] = "APPLICATION_CATEGORY"
    application_category_filter: Annotated[
        FirewallPolicyApplicationCategoryFilter,
        Field(
            alias="applicationCategoryFilter", description="Match destination traffic by DPI application categories."
        ),
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None


class FirewallPolicyDestinationApplicationFilter(ApiModel):
    """Firewall policy destination application filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["APPLICATION"] = "APPLICATION"
    application_filter: Annotated[
        FirewallPolicyApplicationFilter,
        Field(alias="applicationFilter", description="Match destination traffic by DPI applications."),
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None


class FirewallPolicyDestinationDomainFilter(ApiModel):
    """Firewall policy destination domain filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DOMAIN"] = "DOMAIN"
    domain_filter: Annotated[
        FirewallPolicyDomainFilter, Field(alias="domainFilter", description="Match destination traffic by domains.")
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None


class FirewallPolicyDestinationIpAddressFilter(ApiModel):
    """Firewall policy destination IP address filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS"] = "IP_ADDRESS"
    ip_address_filter: Annotated[
        FirewallPolicyIpAddressFilter,
        Field(alias="ipAddressFilter", description="Match destination traffic by IP addresses."),
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None


class FirewallPolicyDestinationIpv6IidFilter(ApiModel):
    """Firewall policy destination IPv6 IID filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV6_IID"] = "IPV6_IID"
    ipv6_iid_filter: Annotated[
        FirewallPolicyIpv6InterfaceIdentifierFilter,
        Field(alias="ipv6IidFilter", description="Match destination traffic by IPv6 interface identifier."),
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None


class FirewallPolicyDestinationNetworkFilter(ApiModel):
    """Firewall policy destination network filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NETWORK"] = "NETWORK"
    network_filter: Annotated[
        FirewallPolicyNetworkFilter, Field(alias="networkFilter", description="Match destination traffic by networks.")
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None


class FirewallPolicyDestinationPortFilter(ApiModel):
    """Firewall policy destination port filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORT"] = "PORT"
    port_filter: Annotated[
        FirewallPolicyPortFilter, Field(alias="portFilter", description="Match destination traffic by ports.")
    ]


class FirewallPolicyDestinationRegionFilter(ApiModel):
    """Firewall policy destination region filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["REGION"] = "REGION"
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None
    region_filter: Annotated[
        FirewallPolicyRegionFilter, Field(alias="regionFilter", description="Match destination traffic by regions.")
    ]


class FirewallPolicyDestinationSiteToSiteVpnTunnelFilter(ApiModel):
    """Firewall policy destination site to site VPN tunnel filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SITE_TO_SITE_VPN_TUNNEL"] = "SITE_TO_SITE_VPN_TUNNEL"
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None
    site_to_site_vpn_tunnel_filter: Annotated[
        FirewallPolicySiteToSiteVpnTunnelFilter,
        Field(alias="siteToSiteVpnTunnelFilter", description="Match destination traffic by site-to-site VPN tunnel."),
    ]


type FirewallPolicyDestinationTrafficFilter = Annotated[
    Annotated[FirewallPolicyDestinationApplicationFilter, Tag("FirewallPolicyDestinationApplicationFilter")]
    | Annotated[
        FirewallPolicyDestinationApplicationCategoryFilter, Tag("FirewallPolicyDestinationApplicationCategoryFilter")
    ]
    | Annotated[FirewallPolicyDestinationDomainFilter, Tag("FirewallPolicyDestinationDomainFilter")]
    | Annotated[FirewallPolicyDestinationIpv6IidFilter, Tag("FirewallPolicyDestinationIpv6IidFilter")]
    | Annotated[FirewallPolicyDestinationIpAddressFilter, Tag("FirewallPolicyDestinationIpAddressFilter")]
    | Annotated[FirewallPolicyDestinationNetworkFilter, Tag("FirewallPolicyDestinationNetworkFilter")]
    | Annotated[FirewallPolicyDestinationPortFilter, Tag("FirewallPolicyDestinationPortFilter")]
    | Annotated[FirewallPolicyDestinationRegionFilter, Tag("FirewallPolicyDestinationRegionFilter")]
    | Annotated[
        FirewallPolicyDestinationSiteToSiteVpnTunnelFilter, Tag("FirewallPolicyDestinationSiteToSiteVpnTunnelFilter")
    ]
    | Annotated[FirewallPolicyDestinationVpnServerFilter, Tag("FirewallPolicyDestinationVpnServerFilter")]
    | Annotated[OtherFirewallPolicyDestinationTrafficFilter, Tag("OtherFirewallPolicyDestinationTrafficFilter")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "APPLICATION": "FirewallPolicyDestinationApplicationFilter",
                "APPLICATION_CATEGORY": "FirewallPolicyDestinationApplicationCategoryFilter",
                "DOMAIN": "FirewallPolicyDestinationDomainFilter",
                "IPV6_IID": "FirewallPolicyDestinationIpv6IidFilter",
                "IP_ADDRESS": "FirewallPolicyDestinationIpAddressFilter",
                "NETWORK": "FirewallPolicyDestinationNetworkFilter",
                "PORT": "FirewallPolicyDestinationPortFilter",
                "REGION": "FirewallPolicyDestinationRegionFilter",
                "SITE_TO_SITE_VPN_TUNNEL": "FirewallPolicyDestinationSiteToSiteVpnTunnelFilter",
                "VPN_SERVER": "FirewallPolicyDestinationVpnServerFilter",
            },
            "OtherFirewallPolicyDestinationTrafficFilter",
        )
    ),
]
"""Firewall policy destination traffic filter: one of its variants, by `type`; `OtherFirewallPolicyDestinationTrafficFilter` for one siteline doesn't know."""


class FirewallPolicyDestinationVpnServerFilter(ApiModel):
    """Firewall policy destination VPN server filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["VPN_SERVER"] = "VPN_SERVER"
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(
            alias="portFilter", description="Match destination traffic additionally by ports. If null, match all ports."
        ),
    ] = None
    vpn_server_filter: Annotated[
        FirewallPolicyVpnServerFilter,
        Field(alias="vpnServerFilter", description="Match destination traffic by VPN servers."),
    ]


type FirewallPolicyDomainFilter = Annotated[
    Annotated[FirewallPolicySpecificDomainFilter, Tag("FirewallPolicySpecificDomainFilter")]
    | Annotated[OtherFirewallPolicyDomainFilter, Tag("OtherFirewallPolicyDomainFilter")],
    Discriminator(
        tag_of("type", "type", {"DOMAINS": "FirewallPolicySpecificDomainFilter"}, "OtherFirewallPolicyDomainFilter")
    ),
]
"""Firewall policy domain filter: one of its variants, by `type`; `OtherFirewallPolicyDomainFilter` for one siteline doesn't know."""


type FirewallPolicyIpAddressFilter = Annotated[
    Annotated[FirewallPolicySpecificIpAddressFilter, Tag("FirewallPolicySpecificIpAddressFilter")]
    | Annotated[
        FirewallPolicyIpAddressTrafficMatchingListFilter, Tag("FirewallPolicyIpAddressTrafficMatchingListFilter")
    ]
    | Annotated[OtherFirewallPolicyIpAddressFilter, Tag("OtherFirewallPolicyIpAddressFilter")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IP_ADDRESSES": "FirewallPolicySpecificIpAddressFilter",
                "TRAFFIC_MATCHING_LIST": "FirewallPolicyIpAddressTrafficMatchingListFilter",
            },
            "OtherFirewallPolicyIpAddressFilter",
        )
    ),
]
"""Match traffic originating from, or destined to selected IP addresses: one of its variants, by `type`; `OtherFirewallPolicyIpAddressFilter` for one siteline doesn't know."""


class FirewallPolicyIpAddressTrafficMatchingListFilter(ApiModel):
    """Firewall policy IP address traffic matching list filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TRAFFIC_MATCHING_LIST"] = "TRAFFIC_MATCHING_LIST"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all IP addresses except the specified ones.")
    ]
    traffic_matching_list_id: Annotated[
        UUID,
        Field(
            alias="trafficMatchingListId", description="ID of Traffic Matching List containing IP addresses to match."
        ),
    ]


class FirewallPolicyIpMatchingIpAddress(ApiModel):
    """Firewall policy IP matching IP address"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS"] = "IP_ADDRESS"
    value: Annotated[str, Field(description="IP address to match.")]


class FirewallPolicyIpMatchingRange(ApiModel):
    """Firewall policy IP matching range"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS_RANGE"] = "IP_ADDRESS_RANGE"
    start: Annotated[str, Field(description="First IP address from range to match.")]
    stop: Annotated[str, Field(description="Last IP address from range to match.")]


class FirewallPolicyIpMatchingSubnet(ApiModel):
    """Firewall policy IP matching subnet"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SUBNET"] = "SUBNET"
    value: Annotated[str, Field(description="IP subnet in CIDR notation to match.")]


type FirewallPolicyIpProtocolScope = Annotated[
    Annotated[FirewallPolicyIpv4ProtocolScope, Tag("FirewallPolicyIpv4ProtocolScope")]
    | Annotated[FirewallPolicyIpv4AndIpv6ProtocolScope, Tag("FirewallPolicyIpv4AndIpv6ProtocolScope")]
    | Annotated[FirewallPolicyIpv6ProtocolScope, Tag("FirewallPolicyIpv6ProtocolScope")]
    | Annotated[OtherFirewallPolicyIpProtocolScope, Tag("OtherFirewallPolicyIpProtocolScope")],
    Discriminator(
        tag_of(
            "ipVersion",
            "ip_version",
            {
                "IPV4": "FirewallPolicyIpv4ProtocolScope",
                "IPV4_AND_IPV6": "FirewallPolicyIpv4AndIpv6ProtocolScope",
                "IPV6": "FirewallPolicyIpv6ProtocolScope",
            },
            "OtherFirewallPolicyIpProtocolScope",
        )
    ),
]
"""Defines rules for matching by IP version and protocol: one of its variants, by `ip_version`; `OtherFirewallPolicyIpProtocolScope` for one siteline doesn't know."""


type FirewallPolicyIpv4AndIpv6NamedProtocol = Annotated[
    Annotated[FirewallPolicyIpv4AndIpv6NamedProtocolDefault, Tag("FirewallPolicyIpv4AndIpv6NamedProtocolDefault")]
    | Annotated[OtherFirewallPolicyIpv4AndIpv6NamedProtocol, Tag("OtherFirewallPolicyIpv4AndIpv6NamedProtocol")],
    Discriminator(
        tag_of(
            "name",
            "name",
            {
                "AH": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "DCCP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "EIGRP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "ESP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "GRE": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "IPCOMP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "ISIS": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "L2TP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "MANET": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "MOBILITY_HEADER": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "MPLS_IN_IP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "OSPF": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "PIM": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "RSVP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "SCTP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "SHIM6": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "TCP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "UDP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
                "VRRP": "FirewallPolicyIpv4AndIpv6NamedProtocolDefault",
            },
            "OtherFirewallPolicyIpv4AndIpv6NamedProtocol",
        )
    ),
]
"""Defines rules for matching by protocol name: one of its variants, by `name`; `OtherFirewallPolicyIpv4AndIpv6NamedProtocol` for one siteline doesn't know."""


class FirewallPolicyIpv4AndIpv6NamedProtocolDefault(ApiModel):
    """Firewall policy IPv4 and IPv6 named protocol default"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal[
        "AH",
        "DCCP",
        "EIGRP",
        "ESP",
        "GRE",
        "IPCOMP",
        "ISIS",
        "L2TP",
        "MANET",
        "MOBILITY_HEADER",
        "MPLS_IN_IP",
        "OSPF",
        "PIM",
        "RSVP",
        "SCTP",
        "SHIM6",
        "TCP",
        "UDP",
        "VRRP",
    ] = "AH"


class FirewallPolicyIpv4AndIpv6NamedProtocolFilter(ApiModel):
    """Firewall policy IPv4 and IPv6 named protocol filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NAMED_PROTOCOL"] = "NAMED_PROTOCOL"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all protocols except the specified protocol.")
    ]
    protocol: FirewallPolicyIpv4AndIpv6NamedProtocol


type FirewallPolicyIpv4AndIpv6Protocol = Annotated[
    Annotated[FirewallPolicyIpv4AndIpv6NamedProtocolFilter, Tag("FirewallPolicyIpv4AndIpv6NamedProtocolFilter")]
    | Annotated[FirewallPolicyIpv4AndIpv6ProtocolPresetFilter, Tag("FirewallPolicyIpv4AndIpv6ProtocolPresetFilter")]
    | Annotated[FirewallPolicyIpv4AndIpv6ProtocolNumber, Tag("FirewallPolicyIpv4AndIpv6ProtocolNumber")]
    | Annotated[OtherFirewallPolicyIpv4AndIpv6Protocol, Tag("OtherFirewallPolicyIpv4AndIpv6Protocol")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "NAMED_PROTOCOL": "FirewallPolicyIpv4AndIpv6NamedProtocolFilter",
                "PRESET": "FirewallPolicyIpv4AndIpv6ProtocolPresetFilter",
                "PROTOCOL_NUMBER": "FirewallPolicyIpv4AndIpv6ProtocolNumber",
            },
            "OtherFirewallPolicyIpv4AndIpv6Protocol",
        )
    ),
]
"""Defines protocol matching. If null, matches all protocols: one of its variants, by `type`; `OtherFirewallPolicyIpv4AndIpv6Protocol` for one siteline doesn't know."""


class FirewallPolicyIpv4AndIpv6ProtocolNumber(ApiModel):
    """Defines rules for matching by protocol number."""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PROTOCOL_NUMBER"] = "PROTOCOL_NUMBER"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all protocols except the specified protocol.")
    ]
    protocol_number: Annotated[int, Field(alias="protocolNumber", description="Protocol number as defined by IANA.")]


type FirewallPolicyIpv4AndIpv6ProtocolPreset = Annotated[
    Annotated[FirewallPolicyIpv4AndIpv6ProtocolPresetTcpUdp, Tag("FirewallPolicyIpv4AndIpv6ProtocolPresetTcpUdp")]
    | Annotated[OtherFirewallPolicyIpv4AndIpv6ProtocolPreset, Tag("OtherFirewallPolicyIpv4AndIpv6ProtocolPreset")],
    Discriminator(
        tag_of(
            "name",
            "name",
            {"TCP_UDP": "FirewallPolicyIpv4AndIpv6ProtocolPresetTcpUdp"},
            "OtherFirewallPolicyIpv4AndIpv6ProtocolPreset",
        )
    ),
]
"""Defines rules for matching by protocol preset: one of its variants, by `name`; `OtherFirewallPolicyIpv4AndIpv6ProtocolPreset` for one siteline doesn't know."""


class FirewallPolicyIpv4AndIpv6ProtocolPresetFilter(ApiModel):
    """Firewall policy IPv4 and IPv6 protocol preset filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PRESET"] = "PRESET"
    preset: FirewallPolicyIpv4AndIpv6ProtocolPreset


class FirewallPolicyIpv4AndIpv6ProtocolPresetTcpUdp(ApiModel):
    """Firewall policy IPv4 and IPv6 protocol preset TCP UDP"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal["TCP_UDP"] = "TCP_UDP"


class FirewallPolicyIpv4AndIpv6ProtocolScope(ApiModel):
    """Firewall policy IPv4 and IPv6 protocol scope"""

    _tags: ClassVar[tuple[str, ...]] = ("ip_version",)

    ip_version: Annotated[Literal["IPV4_AND_IPV6"], Field(alias="ipVersion")] = "IPV4_AND_IPV6"
    protocol_filter: Annotated[FirewallPolicyIpv4AndIpv6Protocol | None, Field(alias="protocolFilter")] = None


type FirewallPolicyIpv4NamedProtocol = Annotated[
    Annotated[FirewallPolicyIpv4NamedProtocolDefault, Tag("FirewallPolicyIpv4NamedProtocolDefault")]
    | Annotated[FirewallPolicyIpv4NamedProtocolIcmp, Tag("FirewallPolicyIpv4NamedProtocolIcmp")]
    | Annotated[OtherFirewallPolicyIpv4NamedProtocol, Tag("OtherFirewallPolicyIpv4NamedProtocol")],
    Discriminator(
        tag_of(
            "name",
            "name",
            {
                "AH": "FirewallPolicyIpv4NamedProtocolDefault",
                "AX_25": "FirewallPolicyIpv4NamedProtocolDefault",
                "DCCP": "FirewallPolicyIpv4NamedProtocolDefault",
                "DDP": "FirewallPolicyIpv4NamedProtocolDefault",
                "EGP": "FirewallPolicyIpv4NamedProtocolDefault",
                "EIGRP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ENCAP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ESP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ETHERIP": "FirewallPolicyIpv4NamedProtocolDefault",
                "FC": "FirewallPolicyIpv4NamedProtocolDefault",
                "GGP": "FirewallPolicyIpv4NamedProtocolDefault",
                "GRE": "FirewallPolicyIpv4NamedProtocolDefault",
                "HIP": "FirewallPolicyIpv4NamedProtocolDefault",
                "HMP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ICMP": "FirewallPolicyIpv4NamedProtocolIcmp",
                "IDPR_CMTP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IDRP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IGMP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IGP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IPCOMP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IPENCAP": "FirewallPolicyIpv4NamedProtocolDefault",
                "IPIP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ISIS": "FirewallPolicyIpv4NamedProtocolDefault",
                "ISO_TP4": "FirewallPolicyIpv4NamedProtocolDefault",
                "L2TP": "FirewallPolicyIpv4NamedProtocolDefault",
                "MANET": "FirewallPolicyIpv4NamedProtocolDefault",
                "MOBILITY_HEADER": "FirewallPolicyIpv4NamedProtocolDefault",
                "MPLS_IN_IP": "FirewallPolicyIpv4NamedProtocolDefault",
                "OSPF": "FirewallPolicyIpv4NamedProtocolDefault",
                "PIM": "FirewallPolicyIpv4NamedProtocolDefault",
                "PUP": "FirewallPolicyIpv4NamedProtocolDefault",
                "RDP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ROHC": "FirewallPolicyIpv4NamedProtocolDefault",
                "RSPF": "FirewallPolicyIpv4NamedProtocolDefault",
                "RSVP": "FirewallPolicyIpv4NamedProtocolDefault",
                "SCTP": "FirewallPolicyIpv4NamedProtocolDefault",
                "SHIM6": "FirewallPolicyIpv4NamedProtocolDefault",
                "SKIP": "FirewallPolicyIpv4NamedProtocolDefault",
                "ST": "FirewallPolicyIpv4NamedProtocolDefault",
                "TCP": "FirewallPolicyIpv4NamedProtocolDefault",
                "UDP": "FirewallPolicyIpv4NamedProtocolDefault",
                "UDPLITE": "FirewallPolicyIpv4NamedProtocolDefault",
                "VMTP": "FirewallPolicyIpv4NamedProtocolDefault",
                "VRRP": "FirewallPolicyIpv4NamedProtocolDefault",
                "WESP": "FirewallPolicyIpv4NamedProtocolDefault",
                "XNS_IDP": "FirewallPolicyIpv4NamedProtocolDefault",
                "XTP": "FirewallPolicyIpv4NamedProtocolDefault",
            },
            "OtherFirewallPolicyIpv4NamedProtocol",
        )
    ),
]
"""Defines rules for matching by protocol name: one of its variants, by `name`; `OtherFirewallPolicyIpv4NamedProtocol` for one siteline doesn't know."""


class FirewallPolicyIpv4NamedProtocolDefault(ApiModel):
    """Firewall policy IPv4 named protocol default"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal[
        "AH",
        "AX_25",
        "DCCP",
        "DDP",
        "EGP",
        "EIGRP",
        "ENCAP",
        "ESP",
        "ETHERIP",
        "FC",
        "GGP",
        "GRE",
        "HIP",
        "HMP",
        "IDPR_CMTP",
        "IDRP",
        "IGMP",
        "IGP",
        "IP",
        "IPCOMP",
        "IPENCAP",
        "IPIP",
        "ISIS",
        "ISO_TP4",
        "L2TP",
        "MANET",
        "MOBILITY_HEADER",
        "MPLS_IN_IP",
        "OSPF",
        "PIM",
        "PUP",
        "RDP",
        "ROHC",
        "RSPF",
        "RSVP",
        "SCTP",
        "SHIM6",
        "SKIP",
        "ST",
        "TCP",
        "UDP",
        "UDPLITE",
        "VMTP",
        "VRRP",
        "WESP",
        "XNS_IDP",
        "XTP",
    ] = "AH"


class FirewallPolicyIpv4NamedProtocolFilter(ApiModel):
    """Firewall policy IPv4 named protocol filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NAMED_PROTOCOL"] = "NAMED_PROTOCOL"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all protocols except the specified protocol.")
    ]
    protocol: FirewallPolicyIpv4NamedProtocol


class FirewallPolicyIpv4NamedProtocolIcmp(ApiModel):
    """Firewall policy IPv4 named protocol ICMP"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal["ICMP"] = "ICMP"
    typename_filter: Annotated[
        Literal[
            "ADDRESS_MASK_REPLY",
            "ADDRESS_MASK_REQUEST",
            "COMMUNICATION_PROHIBITED",
            "DESTINATION_UNREACHABLE",
            "ECHO_REPLY",
            "ECHO_REQUEST",
            "FRAGMENTATION_NEEDED",
            "HOST_PRECEDENCE_VIOLATION",
            "HOST_PROHIBITED",
            "HOST_REDIRECT",
            "HOST_UNKNOWN",
            "HOST_UNREACHABLE",
            "IP_HEADER_BAD",
            "NETWORK_PROHIBITED",
            "NETWORK_REDIRECT",
            "NETWORK_UNKNOWN",
            "NETWORK_UNREACHABLE",
            "PARAMETER_PROBLEM",
            "PORT_UNREACHABLE",
            "PRECEDENCE_CUTOFF",
            "PROTOCOL_UNREACHABLE",
            "REDIRECT",
            "REQUIRED_OPTION_MISSING",
            "ROUTER_ADVERTISEMENT",
            "ROUTER_SOLICITATION",
            "SOURCE_QUENCH",
            "SOURCE_ROUTE_FAILED",
            "TIME_EXCEEDED",
            "TIMESTAMP_REPLY",
            "TIMESTAMP_REQUEST",
            "TOS_HOST_REDIRECT",
            "TOS_HOST_UNREACHABLE",
            "TOS_NETWORK_REDIRECT",
            "TOS_NETWORK_UNREACHABLE",
            "TTL_ZERO_DURING_REASSEMBLY",
            "TTL_ZERO_DURING_TRANSIT",
        ]
        | str
        | None,
        Field(alias="typenameFilter", description="Match specific type of ICMP traffic. If null, matches all types."),
    ] = None


type FirewallPolicyIpv4Protocol = Annotated[
    Annotated[FirewallPolicyIpv4NamedProtocolFilter, Tag("FirewallPolicyIpv4NamedProtocolFilter")]
    | Annotated[FirewallPolicyIpv4ProtocolPresetFilter, Tag("FirewallPolicyIpv4ProtocolPresetFilter")]
    | Annotated[FirewallPolicyIpv4ProtocolNumber, Tag("FirewallPolicyIpv4ProtocolNumber")]
    | Annotated[OtherFirewallPolicyIpv4Protocol, Tag("OtherFirewallPolicyIpv4Protocol")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "NAMED_PROTOCOL": "FirewallPolicyIpv4NamedProtocolFilter",
                "PRESET": "FirewallPolicyIpv4ProtocolPresetFilter",
                "PROTOCOL_NUMBER": "FirewallPolicyIpv4ProtocolNumber",
            },
            "OtherFirewallPolicyIpv4Protocol",
        )
    ),
]
"""Defines protocol matching. If null, matches all protocols: one of its variants, by `type`; `OtherFirewallPolicyIpv4Protocol` for one siteline doesn't know."""


class FirewallPolicyIpv4ProtocolNumber(ApiModel):
    """Defines rules for matching by protocol number."""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PROTOCOL_NUMBER"] = "PROTOCOL_NUMBER"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all protocols except the specified protocol.")
    ]
    protocol_number: Annotated[int, Field(alias="protocolNumber", description="Protocol number as defined by IANA.")]


type FirewallPolicyIpv4ProtocolPreset = Annotated[
    Annotated[FirewallPolicyIpv4ProtocolPresetTcpUdp, Tag("FirewallPolicyIpv4ProtocolPresetTcpUdp")]
    | Annotated[OtherFirewallPolicyIpv4ProtocolPreset, Tag("OtherFirewallPolicyIpv4ProtocolPreset")],
    Discriminator(
        tag_of(
            "name",
            "name",
            {"TCP_UDP": "FirewallPolicyIpv4ProtocolPresetTcpUdp"},
            "OtherFirewallPolicyIpv4ProtocolPreset",
        )
    ),
]
"""Defines rules for matching by protocol preset: one of its variants, by `name`; `OtherFirewallPolicyIpv4ProtocolPreset` for one siteline doesn't know."""


class FirewallPolicyIpv4ProtocolPresetFilter(ApiModel):
    """Firewall policy IPv4 protocol preset filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PRESET"] = "PRESET"
    preset: FirewallPolicyIpv4ProtocolPreset


class FirewallPolicyIpv4ProtocolPresetTcpUdp(ApiModel):
    """Firewall policy IPv4 protocol preset TCP UDP"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal["TCP_UDP"] = "TCP_UDP"


class FirewallPolicyIpv4ProtocolScope(ApiModel):
    """Firewall policy IPv4 protocol scope"""

    _tags: ClassVar[tuple[str, ...]] = ("ip_version",)

    ip_version: Annotated[Literal["IPV4"], Field(alias="ipVersion")] = "IPV4"
    protocol_filter: Annotated[FirewallPolicyIpv4Protocol | None, Field(alias="protocolFilter")] = None


class FirewallPolicyIpv6InterfaceIdentifierFilter(ApiModel):
    """Firewall policy IPv6 interface identifier filter"""

    ipv6_iid: Annotated[str, Field(alias="ipv6Iid", description="IPv6 Interface Identifier.")]
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all IPv6 IIDs except the specified one.")
    ]


type FirewallPolicyIpv6NamedProtocol = Annotated[
    Annotated[FirewallPolicyIpv6NamedProtocolDefault, Tag("FirewallPolicyIpv6NamedProtocolDefault")]
    | Annotated[FirewallPolicyIpv6NamedProtocolIcmpv6, Tag("FirewallPolicyIpv6NamedProtocolIcmpv6")]
    | Annotated[OtherFirewallPolicyIpv6NamedProtocol, Tag("OtherFirewallPolicyIpv6NamedProtocol")],
    Discriminator(
        tag_of(
            "name",
            "name",
            {
                "AH": "FirewallPolicyIpv6NamedProtocolDefault",
                "DCCP": "FirewallPolicyIpv6NamedProtocolDefault",
                "EIGRP": "FirewallPolicyIpv6NamedProtocolDefault",
                "ESP": "FirewallPolicyIpv6NamedProtocolDefault",
                "GRE": "FirewallPolicyIpv6NamedProtocolDefault",
                "ICMPV6": "FirewallPolicyIpv6NamedProtocolIcmpv6",
                "IPCOMP": "FirewallPolicyIpv6NamedProtocolDefault",
                "IPV6": "FirewallPolicyIpv6NamedProtocolDefault",
                "IPV6_FRAG": "FirewallPolicyIpv6NamedProtocolDefault",
                "IPV6_NONXT": "FirewallPolicyIpv6NamedProtocolDefault",
                "IPV6_OPTS": "FirewallPolicyIpv6NamedProtocolDefault",
                "IPV6_ROUTE": "FirewallPolicyIpv6NamedProtocolDefault",
                "ISIS": "FirewallPolicyIpv6NamedProtocolDefault",
                "L2TP": "FirewallPolicyIpv6NamedProtocolDefault",
                "MANET": "FirewallPolicyIpv6NamedProtocolDefault",
                "MOBILITY_HEADER": "FirewallPolicyIpv6NamedProtocolDefault",
                "MPLS_IN_IP": "FirewallPolicyIpv6NamedProtocolDefault",
                "OSPF": "FirewallPolicyIpv6NamedProtocolDefault",
                "PIM": "FirewallPolicyIpv6NamedProtocolDefault",
                "RSVP": "FirewallPolicyIpv6NamedProtocolDefault",
                "SCTP": "FirewallPolicyIpv6NamedProtocolDefault",
                "SHIM6": "FirewallPolicyIpv6NamedProtocolDefault",
                "TCP": "FirewallPolicyIpv6NamedProtocolDefault",
                "UDP": "FirewallPolicyIpv6NamedProtocolDefault",
                "VRRP": "FirewallPolicyIpv6NamedProtocolDefault",
            },
            "OtherFirewallPolicyIpv6NamedProtocol",
        )
    ),
]
"""Defines rules for matching by protocol name: one of its variants, by `name`; `OtherFirewallPolicyIpv6NamedProtocol` for one siteline doesn't know."""


class FirewallPolicyIpv6NamedProtocolDefault(ApiModel):
    """Firewall policy IPv6 named protocol default"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal[
        "AH",
        "DCCP",
        "EIGRP",
        "ESP",
        "GRE",
        "IPCOMP",
        "IPV6",
        "IPV6_FRAG",
        "IPV6_NONXT",
        "IPV6_OPTS",
        "IPV6_ROUTE",
        "ISIS",
        "L2TP",
        "MANET",
        "MOBILITY_HEADER",
        "MPLS_IN_IP",
        "OSPF",
        "PIM",
        "RSVP",
        "SCTP",
        "SHIM6",
        "TCP",
        "UDP",
        "VRRP",
    ] = "AH"


class FirewallPolicyIpv6NamedProtocolFilter(ApiModel):
    """Firewall policy IPv6 named protocol filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NAMED_PROTOCOL"] = "NAMED_PROTOCOL"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all protocols except the specified protocol.")
    ]
    protocol: FirewallPolicyIpv6NamedProtocol


class FirewallPolicyIpv6NamedProtocolIcmpv6(ApiModel):
    """Firewall policy IPv6 named protocol ICMPv6"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal["ICMPV6"] = "ICMPV6"
    typename_filter: Annotated[
        Literal[
            "ADDRESS_UNREACHABLE",
            "BAD_HEADER",
            "BEYOND_SCOPE",
            "COMMUNICATION_PROHIBITED",
            "DESTINATION_UNREACHABLE",
            "ECHO_REPLY",
            "ECHO_REQUEST",
            "FAILED_POLICY",
            "NEIGHBOR_ADVERTISEMENT",
            "NEIGHBOR_SOLICITATION",
            "NO_ROUTE",
            "PACKET_TOO_BIG",
            "PARAMETER_PROBLEM",
            "PORT_UNREACHABLE",
            "REDIRECT",
            "REJECT_ROUTE",
            "ROUTER_ADVERTISEMENT",
            "ROUTER_SOLICITATION",
            "TIME_EXCEEDED",
            "TTL_ZERO_DURING_REASSEMBLY",
            "TTL_ZERO_DURING_TRANSIT",
            "UNKNOWN_HEADER_TYPE",
            "UNKNOWN_OPTION",
        ]
        | str
        | None,
        Field(alias="typenameFilter", description="Match specific type of ICMPv6 traffic. If null, matches all types."),
    ] = None


type FirewallPolicyIpv6Protocol = Annotated[
    Annotated[FirewallPolicyIpv6NamedProtocolFilter, Tag("FirewallPolicyIpv6NamedProtocolFilter")]
    | Annotated[FirewallPolicyIpv6ProtocolPresetFilter, Tag("FirewallPolicyIpv6ProtocolPresetFilter")]
    | Annotated[FirewallPolicyIpv4ProtocolNumber, Tag("FirewallPolicyIpv4ProtocolNumber")]
    | Annotated[OtherFirewallPolicyIpv6Protocol, Tag("OtherFirewallPolicyIpv6Protocol")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "NAMED_PROTOCOL": "FirewallPolicyIpv6NamedProtocolFilter",
                "PRESET": "FirewallPolicyIpv6ProtocolPresetFilter",
                "PROTOCOL_NUMBER": "FirewallPolicyIpv4ProtocolNumber",
            },
            "OtherFirewallPolicyIpv6Protocol",
        )
    ),
]
"""Defines protocol matching. If null, matches all protocols: one of its variants, by `type`; `OtherFirewallPolicyIpv6Protocol` for one siteline doesn't know."""


type FirewallPolicyIpv6ProtocolPreset = Annotated[
    Annotated[FirewallPolicyIpv6ProtocolPresetTcpUdp, Tag("FirewallPolicyIpv6ProtocolPresetTcpUdp")]
    | Annotated[OtherFirewallPolicyIpv6ProtocolPreset, Tag("OtherFirewallPolicyIpv6ProtocolPreset")],
    Discriminator(
        tag_of(
            "name",
            "name",
            {"TCP_UDP": "FirewallPolicyIpv6ProtocolPresetTcpUdp"},
            "OtherFirewallPolicyIpv6ProtocolPreset",
        )
    ),
]
"""Defines rules for matching by protocol preset: one of its variants, by `name`; `OtherFirewallPolicyIpv6ProtocolPreset` for one siteline doesn't know."""


class FirewallPolicyIpv6ProtocolPresetFilter(ApiModel):
    """Firewall policy IPv6 protocol preset filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PRESET"] = "PRESET"
    preset: FirewallPolicyIpv6ProtocolPreset


class FirewallPolicyIpv6ProtocolPresetTcpUdp(ApiModel):
    """Firewall policy IPv6 protocol preset TCP UDP"""

    _tags: ClassVar[tuple[str, ...]] = ("name",)

    name: Literal["TCP_UDP"] = "TCP_UDP"


class FirewallPolicyIpv6ProtocolScope(ApiModel):
    """Firewall policy IPv6 protocol scope"""

    _tags: ClassVar[tuple[str, ...]] = ("ip_version",)

    ip_version: Annotated[Literal["IPV6"], Field(alias="ipVersion")] = "IPV6"
    protocol_filter: Annotated[FirewallPolicyIpv6Protocol | None, Field(alias="protocolFilter")] = None


class FirewallPolicyMacAddressFilter(ApiModel):
    """Firewall policy MAC address filter"""

    mac_addresses: Annotated[list[str], Field(alias="macAddresses", description="Array of MAC addresses to match.")]


class FirewallPolicyNetworkFilter(ApiModel):
    """Firewall policy network filter"""

    match_opposite: Annotated[
        bool,
        Field(
            alias="matchOpposite",
            description="Match on all Networks except the selected.\nNot supported for the External destination zone.",
        ),
    ]
    network_ids: Annotated[
        list[UUID],
        Field(
            alias="networkIds",
            description="Array of Network IDs to match.\nFor the External destination zone, use the WAN and VPN client network IDs listed in that zone's `networkIds`.",
        ),
    ]


class FirewallPolicyOrdering(ApiModel):
    """The order of the user-defined firewall policies between two zones, by ID: those before the predefined policies, and those after. The first policy that matches decides."""

    ordered_firewall_policy_ids: Annotated[OrderedFirewallPolicyIds, Field(alias="orderedFirewallPolicyIds")]


class FirewallPolicyPatch(ApiModel):
    """Firewall policy patch"""

    logging_enabled: Annotated[bool | None, Field(alias="loggingEnabled")] = None
    report_flow_enabled: Annotated[
        bool | None,
        Field(
            alias="reportFlowEnabled",
            description="Report traffic matched by this policy in Insights Flows. Ignored for the predefined Allow Return Traffic policies and the predefined policies allowing only multicast or IPv6 neighbor discovery traffic, which are never reported.",
        ),
    ] = None


type FirewallPolicyPortFilter = Annotated[
    Annotated[FirewallPolicyPortValueFilter, Tag("FirewallPolicyPortValueFilter")]
    | Annotated[FirewallPolicyPortReferenceFilter, Tag("FirewallPolicyPortReferenceFilter")]
    | Annotated[OtherFirewallPolicyPortFilter, Tag("OtherFirewallPolicyPortFilter")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"PORTS": "FirewallPolicyPortValueFilter", "TRAFFIC_MATCHING_LIST": "FirewallPolicyPortReferenceFilter"},
            "OtherFirewallPolicyPortFilter",
        )
    ),
]
"""Defines rules for matching traffic by port: one of its variants, by `type`; `OtherFirewallPolicyPortFilter` for one siteline doesn't know."""


class FirewallPolicyPortReferenceFilter(ApiModel):
    """Firewall policy port reference filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TRAFFIC_MATCHING_LIST"] = "TRAFFIC_MATCHING_LIST"
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all ports except the specified ones.")
    ]
    traffic_matching_list_id: Annotated[
        UUID, Field(alias="trafficMatchingListId", description="ID of Traffic Matching List containing ports to match.")
    ]


class FirewallPolicyPortValueFilter(ApiModel):
    """Firewall policy port value filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORTS"] = "PORTS"
    items: Annotated[list[PortMatching], Field(description="List of ports or port ranges to match.")]
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all ports except the specified ones.")
    ]


class FirewallPolicyRegionFilter(ApiModel):
    """Firewall policy region filter"""

    regions: Annotated[
        list[
            Literal[
                "AD",
                "AE",
                "AF",
                "AG",
                "AI",
                "AL",
                "AM",
                "AO",
                "AQ",
                "AR",
                "AS",
                "AT",
                "AU",
                "AW",
                "AX",
                "AZ",
                "BA",
                "BB",
                "BD",
                "BE",
                "BF",
                "BG",
                "BH",
                "BI",
                "BJ",
                "BL",
                "BM",
                "BN",
                "BO",
                "BQ",
                "BR",
                "BS",
                "BT",
                "BW",
                "BY",
                "BZ",
                "CA",
                "CC",
                "CD",
                "CF",
                "CG",
                "CH",
                "CI",
                "CK",
                "CL",
                "CM",
                "CN",
                "CO",
                "CR",
                "CU",
                "CV",
                "CW",
                "CX",
                "CY",
                "CZ",
                "DE",
                "DJ",
                "DK",
                "DM",
                "DO",
                "DZ",
                "EC",
                "EE",
                "EG",
                "EH",
                "ER",
                "ES",
                "ET",
                "FI",
                "FJ",
                "FK",
                "FM",
                "FO",
                "FR",
                "GA",
                "GB",
                "GD",
                "GE",
                "GF",
                "GG",
                "GH",
                "GI",
                "GL",
                "GM",
                "GN",
                "GP",
                "GQ",
                "GR",
                "GS",
                "GT",
                "GU",
                "GW",
                "GY",
                "HK",
                "HN",
                "HR",
                "HT",
                "HU",
                "ID",
                "IE",
                "IL",
                "IM",
                "IN",
                "IO",
                "IQ",
                "IR",
                "IS",
                "IT",
                "JE",
                "JM",
                "JO",
                "JP",
                "KE",
                "KG",
                "KH",
                "KI",
                "KM",
                "KN",
                "KP",
                "KR",
                "KW",
                "KY",
                "KZ",
                "LA",
                "LB",
                "LC",
                "LI",
                "LK",
                "LR",
                "LS",
                "LT",
                "LU",
                "LV",
                "LY",
                "MA",
                "MC",
                "MD",
                "ME",
                "MF",
                "MG",
                "MH",
                "MK",
                "ML",
                "MM",
                "MN",
                "MO",
                "MP",
                "MQ",
                "MR",
                "MS",
                "MT",
                "MU",
                "MV",
                "MW",
                "MX",
                "MY",
                "MZ",
                "NA",
                "NC",
                "NE",
                "NF",
                "NG",
                "NI",
                "NL",
                "NO",
                "NP",
                "NR",
                "NU",
                "NZ",
                "OM",
                "PA",
                "PE",
                "PF",
                "PG",
                "PH",
                "PK",
                "PL",
                "PM",
                "PN",
                "PR",
                "PS",
                "PT",
                "PW",
                "PY",
                "QA",
                "RE",
                "RO",
                "RS",
                "RU",
                "RW",
                "SA",
                "SB",
                "SC",
                "SD",
                "SE",
                "SG",
                "SH",
                "SI",
                "SJ",
                "SK",
                "SL",
                "SM",
                "SN",
                "SO",
                "SR",
                "SS",
                "ST",
                "SV",
                "SX",
                "SY",
                "SZ",
                "TC",
                "TD",
                "TF",
                "TG",
                "TH",
                "TJ",
                "TK",
                "TL",
                "TM",
                "TN",
                "TO",
                "TR",
                "TT",
                "TV",
                "TW",
                "TZ",
                "UA",
                "UG",
                "UM",
                "US",
                "UY",
                "UZ",
                "VA",
                "VC",
                "VE",
                "VG",
                "VI",
                "VN",
                "VU",
                "WF",
                "WS",
                "XK",
                "YE",
                "YT",
                "ZA",
                "ZM",
                "ZW",
            ]
            | str
        ],
        Field(
            description="Match traffic originating from selected regions. Regions are identified by their ISO 3166-1 alpha-2 country codes."
        ),
    ]


class FirewallPolicySiteToSiteVpnTunnelFilter(ApiModel):
    """Firewall policy site to site VPN tunnel filter"""

    site_to_site_vpn_tunnel_id: Annotated[UUID, Field(alias="siteToSiteVpnTunnelId")]


class FirewallPolicySource(ApiModel):
    """Firewall policy source"""

    traffic_filter: Annotated[FirewallPolicySourceTrafficFilter | None, Field(alias="trafficFilter")] = None
    zone_id: Annotated[
        UUID, Field(alias="zoneId", description="ID of the firewall zone from which the matched traffic originates.")
    ]


class FirewallPolicySourceDomainFilter(ApiModel):
    """Firewall policy source domain filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DOMAIN"] = "DOMAIN"
    domain_filter: Annotated[
        FirewallPolicyDomainFilter, Field(alias="domainFilter", description="Match source traffic by domains.")
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None


class FirewallPolicySourceIpAddressFilter(ApiModel):
    """Firewall policy source IP address filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS"] = "IP_ADDRESS"
    ip_address_filter: Annotated[
        FirewallPolicyIpAddressFilter,
        Field(alias="ipAddressFilter", description="Match source traffic by IP addresses"),
    ]
    mac_address_filter: Annotated[
        str | None,
        Field(
            alias="macAddressFilter",
            description="Match source traffic additionally by a MAC address. If null, match all MAC addresses.",
        ),
    ] = None
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None


class FirewallPolicySourceIpv6IidFilter(ApiModel):
    """Firewall policy source IPv6 IID filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IPV6_IID"] = "IPV6_IID"
    ipv6_iid_filter: Annotated[
        FirewallPolicyIpv6InterfaceIdentifierFilter,
        Field(alias="ipv6IidFilter", description="Match source traffic by IPv6 interface identifier"),
    ]
    mac_address_filter: Annotated[
        str | None,
        Field(
            alias="macAddressFilter",
            description="Match source traffic additionally by a MAC address. If null, match all MAC addresses.",
        ),
    ] = None
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None


class FirewallPolicySourceMacAddressFilter(ApiModel):
    """Firewall policy source MAC address filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MAC_ADDRESS"] = "MAC_ADDRESS"
    mac_address_filter: Annotated[
        FirewallPolicyMacAddressFilter,
        Field(alias="macAddressFilter", description="Match source traffic by MAC addresses."),
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None


class FirewallPolicySourceNetworkFilter(ApiModel):
    """Firewall policy source network filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NETWORK"] = "NETWORK"
    mac_address_filter: Annotated[
        str | None,
        Field(
            alias="macAddressFilter",
            description="Match source traffic additionally by a MAC address. If null, match all MAC addresses.",
        ),
    ] = None
    network_filter: Annotated[
        FirewallPolicyNetworkFilter, Field(alias="networkFilter", description="Match source traffic by networks.")
    ]
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None


class FirewallPolicySourcePortFilter(ApiModel):
    """Firewall policy source port filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PORT"] = "PORT"
    port_filter: Annotated[
        FirewallPolicyPortFilter, Field(alias="portFilter", description="Match source traffic by ports.")
    ]


class FirewallPolicySourceRegionFilter(ApiModel):
    """Firewall policy source region filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["REGION"] = "REGION"
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None
    region_filter: Annotated[
        FirewallPolicyRegionFilter, Field(alias="regionFilter", description="Match source traffic by regions.")
    ]


class FirewallPolicySourceSiteToSiteVpnTunnelFilter(ApiModel):
    """Firewall policy source site to site VPN tunnel filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SITE_TO_SITE_VPN_TUNNEL"] = "SITE_TO_SITE_VPN_TUNNEL"
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None
    site_to_site_vpn_tunnel_filter: Annotated[
        FirewallPolicySiteToSiteVpnTunnelFilter,
        Field(alias="siteToSiteVpnTunnelFilter", description="Match source traffic by site-to-site VPN tunnel."),
    ]


type FirewallPolicySourceTrafficFilter = Annotated[
    Annotated[FirewallPolicySourceDomainFilter, Tag("FirewallPolicySourceDomainFilter")]
    | Annotated[FirewallPolicySourceIpv6IidFilter, Tag("FirewallPolicySourceIpv6IidFilter")]
    | Annotated[FirewallPolicySourceIpAddressFilter, Tag("FirewallPolicySourceIpAddressFilter")]
    | Annotated[FirewallPolicySourceMacAddressFilter, Tag("FirewallPolicySourceMacAddressFilter")]
    | Annotated[FirewallPolicySourceNetworkFilter, Tag("FirewallPolicySourceNetworkFilter")]
    | Annotated[FirewallPolicySourcePortFilter, Tag("FirewallPolicySourcePortFilter")]
    | Annotated[FirewallPolicySourceRegionFilter, Tag("FirewallPolicySourceRegionFilter")]
    | Annotated[FirewallPolicySourceSiteToSiteVpnTunnelFilter, Tag("FirewallPolicySourceSiteToSiteVpnTunnelFilter")]
    | Annotated[FirewallPolicySourceVpnServerFilter, Tag("FirewallPolicySourceVpnServerFilter")]
    | Annotated[OtherFirewallPolicySourceTrafficFilter, Tag("OtherFirewallPolicySourceTrafficFilter")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "DOMAIN": "FirewallPolicySourceDomainFilter",
                "IPV6_IID": "FirewallPolicySourceIpv6IidFilter",
                "IP_ADDRESS": "FirewallPolicySourceIpAddressFilter",
                "MAC_ADDRESS": "FirewallPolicySourceMacAddressFilter",
                "NETWORK": "FirewallPolicySourceNetworkFilter",
                "PORT": "FirewallPolicySourcePortFilter",
                "REGION": "FirewallPolicySourceRegionFilter",
                "SITE_TO_SITE_VPN_TUNNEL": "FirewallPolicySourceSiteToSiteVpnTunnelFilter",
                "VPN_SERVER": "FirewallPolicySourceVpnServerFilter",
            },
            "OtherFirewallPolicySourceTrafficFilter",
        )
    ),
]
"""Firewall policy source traffic filter: one of its variants, by `type`; `OtherFirewallPolicySourceTrafficFilter` for one siteline doesn't know."""


class FirewallPolicySourceVpnServerFilter(ApiModel):
    """Firewall policy source VPN server filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["VPN_SERVER"] = "VPN_SERVER"
    port_filter: Annotated[
        FirewallPolicyPortFilter | None,
        Field(alias="portFilter", description="Match source traffic additionally by ports. If null, match all ports."),
    ] = None
    vpn_server_filter: Annotated[
        FirewallPolicyVpnServerFilter,
        Field(alias="vpnServerFilter", description="Match source traffic by VPN servers."),
    ]


class FirewallPolicySpecificDomainFilter(ApiModel):
    """Firewall policy specific domain filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DOMAINS"] = "DOMAINS"
    domains: Annotated[
        list[str],
        Field(
            description="List of domains to match. Domains are compared case-insensitively, so entries that differ only in case are rejected as duplicates."
        ),
    ]


class FirewallPolicySpecificIpAddressFilter(ApiModel):
    """Firewall policy specific IP address filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESSES"] = "IP_ADDRESSES"
    items: Annotated[
        list[IpMatching], Field(description="List of IP addresses, IP address ranges, or IP subnets to match.")
    ]
    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all IP addresses except the specified ones.")
    ]


class FirewallPolicyVpnServerFilter(ApiModel):
    """Firewall policy VPN server filter"""

    match_opposite: Annotated[bool, Field(alias="matchOpposite")]
    vpn_server_ids: Annotated[list[UUID], Field(alias="vpnServerIds")]


type FirewallSchedule = Annotated[
    Annotated[FirewallScheduleCustom, Tag("FirewallScheduleCustom")]
    | Annotated[FirewallScheduleEveryDay, Tag("FirewallScheduleEveryDay")]
    | Annotated[FirewallScheduleEveryWeek, Tag("FirewallScheduleEveryWeek")]
    | Annotated[FirewallScheduleOneTimeOnly, Tag("FirewallScheduleOneTimeOnly")]
    | Annotated[OtherFirewallSchedule, Tag("OtherFirewallSchedule")],
    Discriminator(
        tag_of(
            "mode",
            "mode",
            {
                "CUSTOM": "FirewallScheduleCustom",
                "EVERY_DAY": "FirewallScheduleEveryDay",
                "EVERY_WEEK": "FirewallScheduleEveryWeek",
                "ONE_TIME_ONLY": "FirewallScheduleOneTimeOnly",
            },
            "OtherFirewallSchedule",
        )
    ),
]
"""Defines date and time when the entity is active. If null, the entity is always active: one of its variants, by `mode`; `OtherFirewallSchedule` for one siteline doesn't know."""


class FirewallScheduleCustom(ApiModel):
    """Firewall schedule custom"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["CUSTOM"] = "CUSTOM"
    repeat_on_days: Annotated[
        list[Literal["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"] | str],
        Field(alias="repeatOnDays"),
    ]
    start_date: Annotated[date, Field(alias="startDate", description="Date in YYYY-MM-DD format. ISO 8601 compliant.")]
    stop_date: Annotated[date, Field(alias="stopDate", description="Date in YYYY-MM-DD format. ISO 8601 compliant.")]
    time_filter: Annotated[FirewallScheduleTime | None, Field(alias="timeFilter")] = None


class FirewallScheduleEveryDay(ApiModel):
    """Firewall schedule every day"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["EVERY_DAY"] = "EVERY_DAY"
    time_filter: Annotated[FirewallScheduleTime, Field(alias="timeFilter")]


class FirewallScheduleEveryWeek(ApiModel):
    """Firewall schedule every week"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["EVERY_WEEK"] = "EVERY_WEEK"
    repeat_on_days: Annotated[
        list[Literal["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"] | str],
        Field(alias="repeatOnDays"),
    ]
    time_filter: Annotated[FirewallScheduleTime | None, Field(alias="timeFilter")] = None


class FirewallScheduleOneTimeOnly(ApiModel):
    """Firewall schedule one time only"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["ONE_TIME_ONLY"] = "ONE_TIME_ONLY"
    date: Annotated[date, Field(description="Date in YYYY-MM-DD format. ISO 8601 compliant.")]
    time_filter: Annotated[FirewallScheduleTime, Field(alias="timeFilter")]


class FirewallScheduleTime(ApiModel):
    """Defines the time range when the entity is active. If null, the entity is active all day."""

    start_time: Annotated[
        str,
        Field(alias="startTime", description="Time in HH:MM format. Uses 24-hour clock system. ISO 8601 compliant."),
    ]
    stop_time: Annotated[
        str, Field(alias="stopTime", description="Time in HH:MM format. Uses 24-hour clock system. ISO 8601 compliant.")
    ]


class FirewallZone(ApiModel):
    """Firewall zone"""

    id: UUID
    metadata: Annotated[
        UserOrSystemDefinedEntityMetadata,
        Field(description="System-defined configurable zones support configuring only attached networks"),
    ]
    name: Annotated[str, Field(description="Name of a firewall zone")]
    network_ids: Annotated[list[UUID], Field(alias="networkIds", description="List of Network IDs")]


class FirewallZoneCreateUpdate(ApiModel):
    """A firewall zone's name and the IDs of its networks."""

    name: Annotated[str, Field(description="Name of a firewall zone")]
    network_ids: Annotated[list[UUID], Field(alias="networkIds", description="List of Network IDs")]


type IpMatching = Annotated[
    Annotated[FirewallPolicyIpMatchingIpAddress, Tag("FirewallPolicyIpMatchingIpAddress")]
    | Annotated[FirewallPolicyIpMatchingRange, Tag("FirewallPolicyIpMatchingRange")]
    | Annotated[FirewallPolicyIpMatchingSubnet, Tag("FirewallPolicyIpMatchingSubnet")]
    | Annotated[OtherIpMatching, Tag("OtherIpMatching")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "IP_ADDRESS": "FirewallPolicyIpMatchingIpAddress",
                "IP_ADDRESS_RANGE": "FirewallPolicyIpMatchingRange",
                "SUBNET": "FirewallPolicyIpMatchingSubnet",
            },
            "OtherIpMatching",
        )
    ),
]
"""IP matching: one of its variants, by `type`; `OtherIpMatching` for one siteline doesn't know."""


class OrderedFirewallPolicyIds(ApiModel):
    """Ordered firewall policy IDs"""

    after_system_defined: Annotated[list[UUID], Field(alias="afterSystemDefined")]
    before_system_defined: Annotated[list[UUID], Field(alias="beforeSystemDefined")]


class OtherFirewallPolicyAction(ApiModel):
    """A variant of `FirewallPolicyAction` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["ALLOW", "BLOCK", "REJECT"]}})]


class OtherFirewallPolicyDestinationTrafficFilter(ApiModel):
    """A variant of `FirewallPolicyDestinationTrafficFilter` siteline doesn't know yet: its common fields."""

    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "APPLICATION",
                        "APPLICATION_CATEGORY",
                        "DOMAIN",
                        "IPV6_IID",
                        "IP_ADDRESS",
                        "NETWORK",
                        "PORT",
                        "REGION",
                        "SITE_TO_SITE_VPN_TUNNEL",
                        "VPN_SERVER",
                    ]
                }
            }
        ),
    ]


class OtherFirewallPolicyDomainFilter(ApiModel):
    """A variant of `FirewallPolicyDomainFilter` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DOMAINS"]}})]


class OtherFirewallPolicyIpAddressFilter(ApiModel):
    """A variant of `FirewallPolicyIpAddressFilter` siteline doesn't know yet: its common fields."""

    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all IP addresses except the specified ones.")
    ]
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IP_ADDRESSES", "TRAFFIC_MATCHING_LIST"]}})]


class OtherFirewallPolicyIpProtocolScope(ApiModel):
    """A variant of `FirewallPolicyIpProtocolScope` siteline doesn't know yet: its common fields."""

    ip_version: Annotated[
        str, Field(alias="ipVersion", json_schema_extra={"not": {"enum": ["IPV4", "IPV4_AND_IPV6", "IPV6"]}})
    ]


class OtherFirewallPolicyIpv4AndIpv6NamedProtocol(ApiModel):
    """A variant of `FirewallPolicyIpv4AndIpv6NamedProtocol` siteline doesn't know yet: its common fields."""

    name: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "AH",
                        "DCCP",
                        "EIGRP",
                        "ESP",
                        "GRE",
                        "IPCOMP",
                        "ISIS",
                        "L2TP",
                        "MANET",
                        "MOBILITY_HEADER",
                        "MPLS_IN_IP",
                        "OSPF",
                        "PIM",
                        "RSVP",
                        "SCTP",
                        "SHIM6",
                        "TCP",
                        "UDP",
                        "VRRP",
                    ]
                }
            }
        ),
    ]


class OtherFirewallPolicyIpv4AndIpv6Protocol(ApiModel):
    """A variant of `FirewallPolicyIpv4AndIpv6Protocol` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["NAMED_PROTOCOL", "PRESET", "PROTOCOL_NUMBER"]}})]


class OtherFirewallPolicyIpv4AndIpv6ProtocolPreset(ApiModel):
    """A variant of `FirewallPolicyIpv4AndIpv6ProtocolPreset` siteline doesn't know yet: its common fields."""

    name: Annotated[str, Field(json_schema_extra={"not": {"enum": ["TCP_UDP"]}})]


class OtherFirewallPolicyIpv4NamedProtocol(ApiModel):
    """A variant of `FirewallPolicyIpv4NamedProtocol` siteline doesn't know yet: its common fields."""

    name: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "AH",
                        "AX_25",
                        "DCCP",
                        "DDP",
                        "EGP",
                        "EIGRP",
                        "ENCAP",
                        "ESP",
                        "ETHERIP",
                        "FC",
                        "GGP",
                        "GRE",
                        "HIP",
                        "HMP",
                        "ICMP",
                        "IDPR_CMTP",
                        "IDRP",
                        "IGMP",
                        "IGP",
                        "IP",
                        "IPCOMP",
                        "IPENCAP",
                        "IPIP",
                        "ISIS",
                        "ISO_TP4",
                        "L2TP",
                        "MANET",
                        "MOBILITY_HEADER",
                        "MPLS_IN_IP",
                        "OSPF",
                        "PIM",
                        "PUP",
                        "RDP",
                        "ROHC",
                        "RSPF",
                        "RSVP",
                        "SCTP",
                        "SHIM6",
                        "SKIP",
                        "ST",
                        "TCP",
                        "UDP",
                        "UDPLITE",
                        "VMTP",
                        "VRRP",
                        "WESP",
                        "XNS_IDP",
                        "XTP",
                    ]
                }
            }
        ),
    ]


class OtherFirewallPolicyIpv4Protocol(ApiModel):
    """A variant of `FirewallPolicyIpv4Protocol` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["NAMED_PROTOCOL", "PRESET", "PROTOCOL_NUMBER"]}})]


class OtherFirewallPolicyIpv4ProtocolPreset(ApiModel):
    """A variant of `FirewallPolicyIpv4ProtocolPreset` siteline doesn't know yet: its common fields."""

    name: Annotated[str, Field(json_schema_extra={"not": {"enum": ["TCP_UDP"]}})]


class OtherFirewallPolicyIpv6NamedProtocol(ApiModel):
    """A variant of `FirewallPolicyIpv6NamedProtocol` siteline doesn't know yet: its common fields."""

    name: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "AH",
                        "DCCP",
                        "EIGRP",
                        "ESP",
                        "GRE",
                        "ICMPV6",
                        "IPCOMP",
                        "IPV6",
                        "IPV6_FRAG",
                        "IPV6_NONXT",
                        "IPV6_OPTS",
                        "IPV6_ROUTE",
                        "ISIS",
                        "L2TP",
                        "MANET",
                        "MOBILITY_HEADER",
                        "MPLS_IN_IP",
                        "OSPF",
                        "PIM",
                        "RSVP",
                        "SCTP",
                        "SHIM6",
                        "TCP",
                        "UDP",
                        "VRRP",
                    ]
                }
            }
        ),
    ]


class OtherFirewallPolicyIpv6Protocol(ApiModel):
    """A variant of `FirewallPolicyIpv6Protocol` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["NAMED_PROTOCOL", "PRESET", "PROTOCOL_NUMBER"]}})]


class OtherFirewallPolicyIpv6ProtocolPreset(ApiModel):
    """A variant of `FirewallPolicyIpv6ProtocolPreset` siteline doesn't know yet: its common fields."""

    name: Annotated[str, Field(json_schema_extra={"not": {"enum": ["TCP_UDP"]}})]


class OtherFirewallPolicyPortFilter(ApiModel):
    """A variant of `FirewallPolicyPortFilter` siteline doesn't know yet: its common fields."""

    match_opposite: Annotated[
        bool, Field(alias="matchOpposite", description="Match on all ports except the specified ones.")
    ]
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["PORTS", "TRAFFIC_MATCHING_LIST"]}})]


class OtherFirewallPolicySourceTrafficFilter(ApiModel):
    """A variant of `FirewallPolicySourceTrafficFilter` siteline doesn't know yet: its common fields."""

    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "DOMAIN",
                        "IPV6_IID",
                        "IP_ADDRESS",
                        "MAC_ADDRESS",
                        "NETWORK",
                        "PORT",
                        "REGION",
                        "SITE_TO_SITE_VPN_TUNNEL",
                        "VPN_SERVER",
                    ]
                }
            }
        ),
    ]


class OtherFirewallSchedule(ApiModel):
    """A variant of `FirewallSchedule` siteline doesn't know yet: its common fields."""

    mode: Annotated[
        str, Field(json_schema_extra={"not": {"enum": ["CUSTOM", "EVERY_DAY", "EVERY_WEEK", "ONE_TIME_ONLY"]}})
    ]


class OtherIpMatching(ApiModel):
    """A variant of `IpMatching` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IP_ADDRESS", "IP_ADDRESS_RANGE", "SUBNET"]}})]
