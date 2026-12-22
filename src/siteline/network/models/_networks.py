# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `networks` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import UserOrSystemDefinedOrOrchestratedEntityMetadata

__all__ = [
    "DhcpConfigurationForIpv6Network",
    "GatewayManagedIpv4Configuration",
    "GatewayManagedIpv4DhcpConfiguration",
    "GatewayManagedIpv4DhcpServerConfiguration",
    "GatewayManagedNetworkCreateUpdate",
    "GatewayManagedNetworkDetails",
    "GatewayManagedNetworkOverview",
    "IpAddressRange",
    "IpAddressRangeSelector",
    "IpAddressSelector",
    "Ipv4DhcpRelayConfiguration",
    "Ipv4DhcpServerConfiguration",
    "Ipv6AddressSuffixRangeSelector",
    "Ipv6ClientAddressAssignment",
    "Ipv6StaticConfiguration",
    "NatOutboundAutoConfiguration",
    "NatOutboundStaticConfiguration",
    "NetworkCreateUpdate",
    "NetworkDetails",
    "NetworkDhcpGuarding",
    "NetworkIpv6Configuration",
    "NetworkOverview",
    "NetworkReferenceDetail",
    "NetworkReferenceResource",
    "NetworkReferences",
    "OtherGatewayManagedIpv4DhcpConfiguration",
    "OtherIpAddressSelector",
    "OtherNetworkCreateUpdate",
    "OtherNetworkDetails",
    "OtherNetworkIpv6Configuration",
    "OtherNetworkOverview",
    "OtherSwitchManagedIpv4DhcpConfiguration",
    "OtherWanNatOutboundConfiguration",
    "PrefixDelegationIpv6Configuration",
    "PxeConfiguration",
    "RouterAdvertisementConfiguration",
    "SingleIpAddressSelector",
    "SwitchManagedIpv4Configuration",
    "SwitchManagedIpv4DhcpConfiguration",
    "SwitchManagedNetworkCreateUpdate",
    "SwitchManagedNetworkDetails",
    "SwitchManagedNetworkOverview",
    "UnmanagedNetworkCreateUpdate",
    "UnmanagedNetworkDetails",
    "UnmanagedNetworkOverview",
    "WanNatOutboundConfiguration",
]


class DhcpConfigurationForIpv6Network(ApiModel):
    """DHCP configuration for IPv6 network"""

    ip_address_suffix_range: Annotated[Ipv6AddressSuffixRangeSelector, Field(alias="ipAddressSuffixRange")]
    lease_time_seconds: Annotated[
        int, Field(alias="leaseTimeSeconds", description="The lease time in seconds for IP addresses in this range.")
    ]


class GatewayManagedIpv4Configuration(ApiModel):
    """Gateway managed IPv4 configuration"""

    additional_host_ip_subnets: Annotated[
        list[str] | None,
        Field(alias="additionalHostIpSubnets", description="Additional host IP subnets assigned to this VLAN."),
    ] = None
    auto_scale_enabled: Annotated[
        bool,
        Field(
            alias="autoScaleEnabled",
            description="Whether the Network can automatically scale its subnet size based on the number of active DHCP leases.",
        ),
    ]
    dhcp_configuration: Annotated[
        GatewayManagedIpv4DhcpConfiguration | None,
        Field(
            alias="dhcpConfiguration",
            description="IPv4 DHCP configuration for this network. If this field is omitted or null, DHCP is not working and hosts must get an address statically or from another server in this broadcast domain.",
        ),
    ] = None
    host_ip_address: Annotated[str, Field(alias="hostIpAddress")]
    nat_outbound_ip_address_configuration: Annotated[
        list[WanNatOutboundConfiguration] | None,
        Field(
            alias="natOutboundIpAddressConfiguration",
            description="List of NAT Outbound Configurations defining which IP addresses are used for NAT translation. This array must contain all WAN interfaces with `static` or `PPPoE` IPv4 connection configuration.",
        ),
    ] = None
    prefix_length: Annotated[int, Field(alias="prefixLength")]


type GatewayManagedIpv4DhcpConfiguration = Annotated[
    Annotated[Ipv4DhcpRelayConfiguration, Tag("Ipv4DhcpRelayConfiguration")]
    | Annotated[GatewayManagedIpv4DhcpServerConfiguration, Tag("GatewayManagedIpv4DhcpServerConfiguration")]
    | Annotated[OtherGatewayManagedIpv4DhcpConfiguration, Tag("OtherGatewayManagedIpv4DhcpConfiguration")],
    Discriminator(
        tag_of(
            "mode",
            "mode",
            {"RELAY": "Ipv4DhcpRelayConfiguration", "SERVER": "GatewayManagedIpv4DhcpServerConfiguration"},
            "OtherGatewayManagedIpv4DhcpConfiguration",
        )
    ),
]
"""Gateway managed IPv4 DHCP configuration: one of its variants, by `mode`; `OtherGatewayManagedIpv4DhcpConfiguration` for one siteline doesn't know."""


class GatewayManagedIpv4DhcpServerConfiguration(ApiModel):
    """Gateway managed IPv4 DHCP server configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["SERVER"] = "SERVER"
    dns_server_ip_addresses_override: Annotated[
        list[str] | None,
        Field(
            alias="dnsServerIpAddressesOverride",
            description="List of DNS servers assigned to client devices by the DHCP server. If none are specified, they will be selected automatically.",
        ),
    ] = None
    domain_name: Annotated[
        str | None,
        Field(alias="domainName", description="Domain name that can be used to access network in the browser."),
    ] = None
    gateway_ip_address_override: Annotated[
        str | None,
        Field(
            alias="gatewayIpAddressOverride",
            description="Gateway IP address provided to DHCP clients. If null, the default gateway will be assigned.",
        ),
    ] = None
    ip_address_range: Annotated[IpAddressRange, Field(alias="ipAddressRange")]
    lease_time_seconds: Annotated[
        int, Field(alias="leaseTimeSeconds", description="The lease time in seconds for addresses in this range.")
    ]
    ntp_server_ip_addresses: Annotated[
        list[str] | None,
        Field(alias="ntpServerIpAddresses", description="Network Time Protocol (NTP) server IP addresses."),
    ] = None
    option43_value: Annotated[
        str | None,
        Field(
            alias="option43Value",
            description="Custom DHCP option (43) \u2014 the value MUST be the UniFi Network application's host IP address.",
        ),
    ] = None
    ping_conflict_detection_enabled: Annotated[bool, Field(alias="pingConflictDetectionEnabled")]
    pxe_configuration: Annotated[
        PxeConfiguration | None,
        Field(alias="pxeConfiguration", description="Pre execution environment configuration for network boot"),
    ] = None
    tftp_server_address: Annotated[
        str | None,
        Field(
            alias="tftpServerAddress",
            description="Trivial File Transfer Protocol (TFTP) server address \u2014 accepts a hostname, URL or IP address.",
        ),
    ] = None
    time_offset_seconds: Annotated[
        int | None, Field(alias="timeOffsetSeconds", description="Time offset in seconds from UTC.")
    ] = None
    wins_server_ip_addresses: Annotated[
        list[str] | None,
        Field(alias="winsServerIpAddresses", description="Windows Internet Name Service (WINS) server IP addresses."),
    ] = None
    wpad_url: Annotated[str | None, Field(alias="wpadUrl", description="Web Proxy Auto-Discovery (WPAD) URL.")] = None


class GatewayManagedNetworkCreateUpdate(ApiModel):
    """Gateway managed network create update"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["GATEWAY"] = "GATEWAY"
    cellular_backup_enabled: Annotated[
        bool,
        Field(
            alias="cellularBackupEnabled",
            description="Whether this network is allowed to use cellular data when WAN connection(s) are down.",
        ),
    ]
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    internet_access_enabled: Annotated[
        bool,
        Field(
            alias="internetAccessEnabled",
            description="Whether the internet access is allowed for the device on this network.",
        ),
    ]
    ipv4_configuration: Annotated[
        GatewayManagedIpv4Configuration,
        Field(alias="ipv4Configuration", description="Details about IPv4 configuration for this Network."),
    ]
    ipv6_configuration: Annotated[
        NetworkIpv6Configuration | None,
        Field(
            alias="ipv6Configuration",
            description="Details about IPv6 configuration for this Network. If this field is omitted or null then IPv6 is not configured on this Network.",
        ),
    ] = None
    isolation_enabled: Annotated[
        bool, Field(alias="isolationEnabled", description="Whether this network is isolated from all other networks.")
    ]
    mdns_forwarding_enabled: Annotated[
        bool | None,
        Field(
            alias="mdnsForwardingEnabled",
            description="Whether this network should participate in mDNS traffic forwarding. If null, the default from the site mDNS setting is used.",
        ),
    ] = None
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]
    zone_id: Annotated[
        UUID | None, Field(alias="zoneId", description="Firewall zone ID associated with this Network.")
    ] = None


class GatewayManagedNetworkDetails(ApiModel):
    """Gateway managed network details"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["GATEWAY"] = "GATEWAY"
    cellular_backup_enabled: Annotated[
        bool,
        Field(
            alias="cellularBackupEnabled",
            description="Whether this network is allowed to use cellular data when WAN connection(s) are down.",
        ),
    ]
    default: bool
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    id: UUID
    internet_access_enabled: Annotated[
        bool,
        Field(
            alias="internetAccessEnabled",
            description="Whether the internet access is allowed for the device on this network.",
        ),
    ]
    ipv4_configuration: Annotated[
        GatewayManagedIpv4Configuration,
        Field(alias="ipv4Configuration", description="Details about IPv4 configuration for this Network."),
    ]
    ipv6_configuration: Annotated[
        NetworkIpv6Configuration | None,
        Field(
            alias="ipv6Configuration",
            description="Details about IPv6 configuration for this Network. If this field is omitted or null then IPv6 is not configured on this Network.",
        ),
    ] = None
    isolation_enabled: Annotated[
        bool, Field(alias="isolationEnabled", description="Whether this network is isolated from all other networks.")
    ]
    mdns_forwarding_enabled: Annotated[
        bool,
        Field(
            alias="mdnsForwardingEnabled",
            description="Whether this network should participate in mDNS traffic forwarding.",
        ),
    ]
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]
    zone_id: Annotated[
        UUID | None, Field(alias="zoneId", description="Firewall zone ID associated with this Network.")
    ] = None


class GatewayManagedNetworkOverview(ApiModel):
    """Gateway managed network overview"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["GATEWAY"] = "GATEWAY"
    default: bool
    enabled: bool
    id: UUID
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]
    zone_id: Annotated[UUID | None, Field(alias="zoneId")] = None


class IpAddressRange(ApiModel):
    """IP address range"""

    start: str
    stop: str


class IpAddressRangeSelector(ApiModel):
    """IP address range selector"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS_RANGE"] = "IP_ADDRESS_RANGE"
    start: str
    stop: str


type IpAddressSelector = Annotated[
    Annotated[SingleIpAddressSelector, Tag("SingleIpAddressSelector")]
    | Annotated[IpAddressRangeSelector, Tag("IpAddressRangeSelector")]
    | Annotated[OtherIpAddressSelector, Tag("OtherIpAddressSelector")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"IP_ADDRESS": "SingleIpAddressSelector", "IP_ADDRESS_RANGE": "IpAddressRangeSelector"},
            "OtherIpAddressSelector",
        )
    ),
]
"""IP address selector: one of its variants, by `type`; `OtherIpAddressSelector` for one siteline doesn't know."""


class Ipv4DhcpRelayConfiguration(ApiModel):
    """IPv4 DHCP relay configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["RELAY"] = "RELAY"
    dhcp_server_ip_addresses: Annotated[
        list[str], Field(alias="dhcpServerIpAddresses", description="DHCP Server IP addresses")
    ]


class Ipv4DhcpServerConfiguration(ApiModel):
    """IPv4 DHCP server configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["SERVER"] = "SERVER"
    dns_server_ip_addresses_override: Annotated[
        list[str] | None,
        Field(
            alias="dnsServerIpAddressesOverride",
            description="List of DNS servers assigned to client devices by the DHCP server. If none are specified, they will be selected automatically.",
        ),
    ] = None
    domain_name: Annotated[
        str | None,
        Field(alias="domainName", description="Domain name that can be used to access network in the browser."),
    ] = None
    gateway_ip_address_override: Annotated[
        str | None,
        Field(
            alias="gatewayIpAddressOverride",
            description="Gateway IP address provided to DHCP clients. If null, the default gateway will be assigned.",
        ),
    ] = None
    ip_address_range: Annotated[IpAddressRange, Field(alias="ipAddressRange")]
    lease_time_seconds: Annotated[
        int, Field(alias="leaseTimeSeconds", description="The lease time in seconds for addresses in this range.")
    ]


class Ipv6AddressSuffixRangeSelector(ApiModel):
    """IPv6 address suffix range selector"""

    start: Annotated[str, Field(description="Start suffix of the DHCPv6 address pool.")]
    stop: Annotated[str, Field(description="End suffix of the DHCPv6 address pool.")]


class Ipv6ClientAddressAssignment(ApiModel):
    """IPv6 client address assignment"""

    dhcp_configuration: Annotated[
        DhcpConfigurationForIpv6Network | None,
        Field(
            alias="dhcpConfiguration",
            description="IPv6 DHCP configuration for this network. At least one addressing method must be active: either enable SLAAC or provide DHCP configuration. If this field is null, SLAAC must be enabled.",
        ),
    ] = None
    slaac_enabled: Annotated[
        bool,
        Field(
            alias="slaacEnabled",
            description="Allows devices to obtain IPv6 addresses via SLAAC (Stateless Address Autoconfiguration) without DHCPv6. At least one addressing method must be active: either enable SLAAC or provide DHCP configuration.",
        ),
    ]


class Ipv6StaticConfiguration(ApiModel):
    """IPv6 static configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("interface_type",)

    interface_type: Annotated[Literal["STATIC"], Field(alias="interfaceType")] = "STATIC"
    additional_host_ip_subnets: Annotated[
        list[str] | None,
        Field(alias="additionalHostIpSubnets", description="Additional host IP subnets assigned to this VLAN."),
    ] = None
    client_address_assignment: Annotated[
        Ipv6ClientAddressAssignment, Field(alias="clientAddressAssignment", description="Client Address Assignment")
    ]
    dns_server_ip_addresses_override: Annotated[
        list[str] | None,
        Field(
            alias="dnsServerIpAddressesOverride",
            description="The IPv6 DNS server addresses assigned to this Network. If none are specified, they will be selected automatically.",
        ),
    ] = None
    host_ip_address: Annotated[
        str, Field(alias="hostIpAddress", description="The static IPv6 address assigned to this Network.")
    ]
    prefix_length: Annotated[int, Field(alias="prefixLength")]
    router_advertisement: Annotated[
        RouterAdvertisementConfiguration | None,
        Field(
            alias="routerAdvertisement",
            description="Router advertisement. Without it, hosts will not autoconfigure addresses and will lack a default route even with DHCPv6.",
        ),
    ] = None


class NatOutboundAutoConfiguration(ApiModel):
    """Nat outbound auto configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["AUTO"] = "AUTO"
    ip_address_selection_mode: Annotated[
        Literal["MAIN", "ALL"] | str,
        Field(
            alias="ipAddressSelectionMode",
            description="IP address selection mode which determines how the IP address will be selected from the group of IP addresses to translate the traffic on network using NAT.",
        ),
    ]
    wan_interface_id: Annotated[UUID, Field(alias="wanInterfaceId")]


class NatOutboundStaticConfiguration(ApiModel):
    """Nat outbound static configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["STATIC"] = "STATIC"
    ip_address_selectors: Annotated[
        list[IpAddressSelector],
        Field(
            alias="ipAddressSelectors",
            description="List of IP addresses or address ranges which determines which IP addresses will be used to translate the traffic on network using NAT.",
        ),
    ]
    wan_interface_id: Annotated[UUID, Field(alias="wanInterfaceId")]


type NetworkCreateUpdate = Annotated[
    Annotated[GatewayManagedNetworkCreateUpdate, Tag("GatewayManagedNetworkCreateUpdate")]
    | Annotated[SwitchManagedNetworkCreateUpdate, Tag("SwitchManagedNetworkCreateUpdate")]
    | Annotated[UnmanagedNetworkCreateUpdate, Tag("UnmanagedNetworkCreateUpdate")]
    | Annotated[OtherNetworkCreateUpdate, Tag("OtherNetworkCreateUpdate")],
    Discriminator(
        tag_of(
            "management",
            "management",
            {
                "GATEWAY": "GatewayManagedNetworkCreateUpdate",
                "SWITCH": "SwitchManagedNetworkCreateUpdate",
                "UNMANAGED": "UnmanagedNetworkCreateUpdate",
            },
            "OtherNetworkCreateUpdate",
        )
    ),
]
"""Network create update: one of its variants, by `management`; `OtherNetworkCreateUpdate` for one siteline doesn't know."""


type NetworkDetails = Annotated[
    Annotated[GatewayManagedNetworkDetails, Tag("GatewayManagedNetworkDetails")]
    | Annotated[SwitchManagedNetworkDetails, Tag("SwitchManagedNetworkDetails")]
    | Annotated[UnmanagedNetworkDetails, Tag("UnmanagedNetworkDetails")]
    | Annotated[OtherNetworkDetails, Tag("OtherNetworkDetails")],
    Discriminator(
        tag_of(
            "management",
            "management",
            {
                "GATEWAY": "GatewayManagedNetworkDetails",
                "SWITCH": "SwitchManagedNetworkDetails",
                "UNMANAGED": "UnmanagedNetworkDetails",
            },
            "OtherNetworkDetails",
        )
    ),
]
"""Network details: one of its variants, by `management`; `OtherNetworkDetails` for one siteline doesn't know."""


class NetworkDhcpGuarding(ApiModel):
    """Details about DHCP Guarding settings for this Network."""

    trusted_dhcp_server_ip_addresses: Annotated[
        list[str], Field(alias="trustedDhcpServerIpAddresses", description="List of trusted DHCP server IP addresses.")
    ]


type NetworkIpv6Configuration = Annotated[
    Annotated[PrefixDelegationIpv6Configuration, Tag("PrefixDelegationIpv6Configuration")]
    | Annotated[Ipv6StaticConfiguration, Tag("Ipv6StaticConfiguration")]
    | Annotated[OtherNetworkIpv6Configuration, Tag("OtherNetworkIpv6Configuration")],
    Discriminator(
        tag_of(
            "interfaceType",
            "interface_type",
            {"PREFIX_DELEGATION": "PrefixDelegationIpv6Configuration", "STATIC": "Ipv6StaticConfiguration"},
            "OtherNetworkIpv6Configuration",
        )
    ),
]
"""Network IPv6 configuration: one of its variants, by `interface_type`; `OtherNetworkIpv6Configuration` for one siteline doesn't know."""


type NetworkOverview = Annotated[
    Annotated[GatewayManagedNetworkOverview, Tag("GatewayManagedNetworkOverview")]
    | Annotated[SwitchManagedNetworkOverview, Tag("SwitchManagedNetworkOverview")]
    | Annotated[UnmanagedNetworkOverview, Tag("UnmanagedNetworkOverview")]
    | Annotated[OtherNetworkOverview, Tag("OtherNetworkOverview")],
    Discriminator(
        tag_of(
            "management",
            "management",
            {
                "GATEWAY": "GatewayManagedNetworkOverview",
                "SWITCH": "SwitchManagedNetworkOverview",
                "UNMANAGED": "UnmanagedNetworkOverview",
            },
            "OtherNetworkOverview",
        )
    ),
]
"""Network overview: one of its variants, by `management`; `OtherNetworkOverview` for one siteline doesn't know."""


class NetworkReferenceDetail(ApiModel):
    """Network reference detail"""

    reference_id: Annotated[UUID, Field(alias="referenceId")]


class NetworkReferenceResource(ApiModel):
    """Network reference resource"""

    reference_count: Annotated[int, Field(alias="referenceCount", description="Number of references of this type")]
    references: Annotated[
        list[NetworkReferenceDetail] | None,
        Field(description="List of references, present only if resourceType has API model defined"),
    ] = None
    resource_type: Annotated[
        Literal["CLIENT", "DEVICE", "STATIC_ROUTE", "OSPF_ROUTE", "NEXT_AI", "WIFI", "NAT_RULE", "SD_WAN", "WAN"] | str,
        Field(alias="resourceType"),
    ]


class NetworkReferences(ApiModel):
    """Network references"""

    reference_resources: Annotated[
        list[NetworkReferenceResource],
        Field(alias="referenceResources", description="List of network reference resources"),
    ]


class OtherGatewayManagedIpv4DhcpConfiguration(ApiModel):
    """A variant of `GatewayManagedIpv4DhcpConfiguration` siteline doesn't know yet: its common fields."""

    mode: Annotated[str, Field(json_schema_extra={"not": {"enum": ["RELAY", "SERVER"]}})]


class OtherIpAddressSelector(ApiModel):
    """A variant of `IpAddressSelector` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IP_ADDRESS", "IP_ADDRESS_RANGE"]}})]


class OtherNetworkCreateUpdate(ApiModel):
    """A variant of `NetworkCreateUpdate` siteline doesn't know yet: its common fields."""

    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    management: Annotated[str, Field(json_schema_extra={"not": {"enum": ["GATEWAY", "SWITCH", "UNMANAGED"]}})]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class OtherNetworkDetails(ApiModel):
    """A variant of `NetworkDetails` siteline doesn't know yet: its common fields."""

    default: bool
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    id: UUID
    management: Annotated[str, Field(json_schema_extra={"not": {"enum": ["GATEWAY", "SWITCH", "UNMANAGED"]}})]
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class OtherNetworkIpv6Configuration(ApiModel):
    """A variant of `NetworkIpv6Configuration` siteline doesn't know yet: its common fields."""

    additional_host_ip_subnets: Annotated[
        list[str] | None,
        Field(alias="additionalHostIpSubnets", description="Additional host IP subnets assigned to this VLAN."),
    ] = None
    client_address_assignment: Annotated[
        Ipv6ClientAddressAssignment, Field(alias="clientAddressAssignment", description="Client Address Assignment")
    ]
    dns_server_ip_addresses_override: Annotated[
        list[str] | None,
        Field(
            alias="dnsServerIpAddressesOverride",
            description="The IPv6 DNS server addresses assigned to this Network. If none are specified, they will be selected automatically.",
        ),
    ] = None
    interface_type: Annotated[
        str, Field(alias="interfaceType", json_schema_extra={"not": {"enum": ["PREFIX_DELEGATION", "STATIC"]}})
    ]
    router_advertisement: Annotated[
        RouterAdvertisementConfiguration | None,
        Field(
            alias="routerAdvertisement",
            description="Router advertisement. Without it, hosts will not autoconfigure addresses and will lack a default route even with DHCPv6.",
        ),
    ] = None


class OtherNetworkOverview(ApiModel):
    """A variant of `NetworkOverview` siteline doesn't know yet: its common fields."""

    default: bool
    enabled: bool
    id: UUID
    management: Annotated[str, Field(json_schema_extra={"not": {"enum": ["GATEWAY", "SWITCH", "UNMANAGED"]}})]
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class OtherSwitchManagedIpv4DhcpConfiguration(ApiModel):
    """A variant of `SwitchManagedIpv4DhcpConfiguration` siteline doesn't know yet: its common fields."""

    mode: Annotated[str, Field(json_schema_extra={"not": {"enum": ["RELAY", "SERVER"]}})]


class OtherWanNatOutboundConfiguration(ApiModel):
    """A variant of `WanNatOutboundConfiguration` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["AUTO", "STATIC"]}})]
    wan_interface_id: Annotated[UUID, Field(alias="wanInterfaceId")]


class PrefixDelegationIpv6Configuration(ApiModel):
    """Prefix delegation IPv6 configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("interface_type",)

    interface_type: Annotated[Literal["PREFIX_DELEGATION"], Field(alias="interfaceType")] = "PREFIX_DELEGATION"
    additional_host_ip_subnets: Annotated[
        list[str] | None,
        Field(alias="additionalHostIpSubnets", description="Additional host IP subnets assigned to this VLAN."),
    ] = None
    client_address_assignment: Annotated[
        Ipv6ClientAddressAssignment, Field(alias="clientAddressAssignment", description="Client Address Assignment")
    ]
    dns_server_ip_addresses_override: Annotated[
        list[str] | None,
        Field(
            alias="dnsServerIpAddressesOverride",
            description="The IPv6 DNS server addresses assigned to this Network. If none are specified, they will be selected automatically.",
        ),
    ] = None
    prefix_delegation_wan_interface_id: Annotated[
        UUID,
        Field(
            alias="prefixDelegationWanInterfaceId",
            description="ID of the WAN interface from which the prefix is delegated.",
        ),
    ]
    router_advertisement: Annotated[
        RouterAdvertisementConfiguration | None,
        Field(
            alias="routerAdvertisement",
            description="Router advertisement. Without it, hosts will not autoconfigure addresses and will lack a default route even with DHCPv6.",
        ),
    ] = None


class PxeConfiguration(ApiModel):
    """Pxe configuration"""

    filename: str
    server_ip_address: Annotated[str, Field(alias="serverIpAddress")]


class RouterAdvertisementConfiguration(ApiModel):
    """Router advertisement configuration"""

    priority: Annotated[Literal["LOW", "MEDIUM", "HIGH"] | str, Field(description="Router advertisement priority.")]


class SingleIpAddressSelector(ApiModel):
    """Single IP address selector"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IP_ADDRESS"] = "IP_ADDRESS"
    value: str


class SwitchManagedIpv4Configuration(ApiModel):
    """Switch managed IPv4 configuration"""

    additional_host_ip_subnets: Annotated[
        list[str] | None,
        Field(alias="additionalHostIpSubnets", description="Additional host IP subnets assigned to this VLAN."),
    ] = None
    auto_scale_enabled: Annotated[
        bool,
        Field(
            alias="autoScaleEnabled",
            description="Whether the Network can automatically scale its subnet size based on the number of active DHCP leases.",
        ),
    ]
    dhcp_configuration: Annotated[
        SwitchManagedIpv4DhcpConfiguration | None,
        Field(
            alias="dhcpConfiguration",
            description="IPv4 DHCP configuration for this network. If this field is omitted or null, DHCP is not working and hosts must get an address statically or from another server in this broadcast domain.",
        ),
    ] = None
    host_ip_address: Annotated[str, Field(alias="hostIpAddress")]
    prefix_length: Annotated[int, Field(alias="prefixLength")]


type SwitchManagedIpv4DhcpConfiguration = Annotated[
    Annotated[Ipv4DhcpRelayConfiguration, Tag("Ipv4DhcpRelayConfiguration")]
    | Annotated[Ipv4DhcpServerConfiguration, Tag("Ipv4DhcpServerConfiguration")]
    | Annotated[OtherSwitchManagedIpv4DhcpConfiguration, Tag("OtherSwitchManagedIpv4DhcpConfiguration")],
    Discriminator(
        tag_of(
            "mode",
            "mode",
            {"RELAY": "Ipv4DhcpRelayConfiguration", "SERVER": "Ipv4DhcpServerConfiguration"},
            "OtherSwitchManagedIpv4DhcpConfiguration",
        )
    ),
]
"""Switch managed IPv4 DHCP configuration: one of its variants, by `mode`; `OtherSwitchManagedIpv4DhcpConfiguration` for one siteline doesn't know."""


class SwitchManagedNetworkCreateUpdate(ApiModel):
    """Switch managed network create update"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["SWITCH"] = "SWITCH"
    cellular_backup_enabled: Annotated[
        bool,
        Field(
            alias="cellularBackupEnabled",
            description="Whether this network is allowed to use cellular data when WAN connection(s) are down.",
        ),
    ]
    device_id: Annotated[
        UUID, Field(alias="deviceId", description="ID of the L3 switching capable device that manages this network.")
    ]
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    ipv4_configuration: Annotated[
        SwitchManagedIpv4Configuration,
        Field(alias="ipv4Configuration", description="Details about IPv4 configuration for this Network."),
    ]
    isolation_enabled: Annotated[
        bool, Field(alias="isolationEnabled", description="Whether this network is isolated from all other networks.")
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class SwitchManagedNetworkDetails(ApiModel):
    """Switch managed network details"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["SWITCH"] = "SWITCH"
    cellular_backup_enabled: Annotated[
        bool,
        Field(
            alias="cellularBackupEnabled",
            description="Whether this network is allowed to use cellular data when WAN connection(s) are down.",
        ),
    ]
    default: bool
    device_id: Annotated[
        UUID, Field(alias="deviceId", description="ID of the L3 switching capable device that manages this network.")
    ]
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    id: UUID
    ipv4_configuration: Annotated[
        SwitchManagedIpv4Configuration,
        Field(alias="ipv4Configuration", description="Details about IPv4 configuration for this Network."),
    ]
    isolation_enabled: Annotated[
        bool, Field(alias="isolationEnabled", description="Whether this network is isolated from all other networks.")
    ]
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class SwitchManagedNetworkOverview(ApiModel):
    """Switch managed network overview"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["SWITCH"] = "SWITCH"
    default: bool
    device_id: Annotated[UUID, Field(alias="deviceId", description="ID of the switch this Network is managed by.")]
    enabled: bool
    id: UUID
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class UnmanagedNetworkCreateUpdate(ApiModel):
    """Unmanaged network create update"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["UNMANAGED"] = "UNMANAGED"
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class UnmanagedNetworkDetails(ApiModel):
    """Unmanaged network details"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["UNMANAGED"] = "UNMANAGED"
    default: bool
    dhcp_guarding: Annotated[
        NetworkDhcpGuarding | None,
        Field(
            alias="dhcpGuarding",
            description="DHCP Guarding settings for this Network. If this field is omitted or null, the feature is disabled",
        ),
    ] = None
    enabled: bool
    id: UUID
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


class UnmanagedNetworkOverview(ApiModel):
    """Unmanaged network overview"""

    _tags: ClassVar[tuple[str, ...]] = ("management",)

    management: Literal["UNMANAGED"] = "UNMANAGED"
    default: bool
    enabled: bool
    id: UUID
    metadata: Annotated[
        UserOrSystemDefinedOrOrchestratedEntityMetadata,
        Field(description="Orchestrated or System-defined configurable network support"),
    ]
    name: str
    vlan_id: Annotated[
        int,
        Field(
            alias="vlanId", description="VLAN ID. Must be 1 for the default network and >= 2 for additional networks."
        ),
    ]


type WanNatOutboundConfiguration = Annotated[
    Annotated[NatOutboundAutoConfiguration, Tag("NatOutboundAutoConfiguration")]
    | Annotated[NatOutboundStaticConfiguration, Tag("NatOutboundStaticConfiguration")]
    | Annotated[OtherWanNatOutboundConfiguration, Tag("OtherWanNatOutboundConfiguration")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"AUTO": "NatOutboundAutoConfiguration", "STATIC": "NatOutboundStaticConfiguration"},
            "OtherWanNatOutboundConfiguration",
        )
    ),
]
"""WAN nat outbound configuration: one of its variants, by `type`; `OtherWanNatOutboundConfiguration` for one siteline doesn't know."""
