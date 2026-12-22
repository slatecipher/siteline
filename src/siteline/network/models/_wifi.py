# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `wifi` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, Secret, tag_of
from siteline.network.models._common import UserOrDerivedOrOrchestratedEntityMetadata

__all__ = [
    "BlackoutScheduleConfiguration",
    "BlackoutScheduleConfigurationPerDay",
    "BroadcastingDeviceFilter",
    "DnsAssistanceConfiguration",
    "IotOptimizedWifiBroadcastCreateUpdate",
    "IotOptimizedWifiBroadcastDetail",
    "IotOptimizedWifiBroadcastOverview",
    "MdnsFilteringConfiguration",
    "MdnsProxyPolicy",
    "MdnsService",
    "MulticastFilteringPolicy",
    "OtherBlackoutScheduleConfigurationPerDay",
    "OtherBroadcastingDeviceFilter",
    "OtherDnsAssistanceConfiguration",
    "OtherMdnsFilteringConfiguration",
    "OtherMdnsProxyPolicy",
    "OtherMdnsService",
    "OtherMulticastFilteringPolicy",
    "OtherWifiBroadcastCreateUpdate",
    "OtherWifiBroadcastDetails",
    "OtherWifiBroadcastOverview",
    "OtherWifiHotspotConfiguration",
    "OtherWifiNetworkReference",
    "OtherWifiRadiusNasIdConfiguration",
    "OtherWifiSecurityConfigurationDetail",
    "OtherWifiSecurityConfigurationOverview",
    "StandardWifiBroadcastCreateUpdate",
    "StandardWifiBroadcastDetail",
    "StandardWifiBroadcastOverview",
    "WifiBasicDataRateConfiguration",
    "WifiBlackoutScheduleConfigurationPerAllDay",
    "WifiBlackoutScheduleConfigurationPerDayWithTimeRange",
    "WifiBlackoutScheduleConfigurationTimeRange",
    "WifiBroadcastCreateUpdate",
    "WifiBroadcastDetails",
    "WifiBroadcastOverview",
    "WifiCaptivePortalConfigurationDetail",
    "WifiClientFilteringPolicy",
    "WifiDerivedNasId",
    "WifiDeviceTagsFilter",
    "WifiDevicesFilter",
    "WifiDnsAssistanceAutoConfiguration",
    "WifiDnsAssistanceManualConfiguration",
    "WifiDtimPeriodConfiguration",
    "WifiEnterpriseRadiusConfiguration",
    "WifiHandoffSuggestionsConfiguration",
    "WifiHotspotConfiguration",
    "WifiHotspotConfigurationOverview",
    "WifiMdnsProxyAllowPolicy",
    "WifiMdnsProxyAutoConfiguration",
    "WifiMdnsProxyBlockPolicy",
    "WifiMdnsProxyCustomConfiguration",
    "WifiMdnsProxyCustomService",
    "WifiMdnsProxyPredefinedService",
    "WifiMulticastFilteringAllowPolicy",
    "WifiMulticastFilteringBlockPolicy",
    "WifiNativeNetwork",
    "WifiNetworkReference",
    "WifiNonEnterpriseRadiusConfiguration",
    "WifiOpenSecurityConfigurationDetail",
    "WifiOpenSecurityConfigurationOverview",
    "WifiPasspointConfigurationDetail",
    "WifiPresharedKey",
    "WifiRadiusMacAuthenticationConfiguration",
    "WifiRadiusNasIdConfiguration",
    "WifiSaeConfiguration",
    "WifiSecurityConfigurationDetail",
    "WifiSecurityConfigurationOverview",
    "WifiSpecificNetwork",
    "WifiUserDefinedNasId",
    "WifiWpa2EnterpriseSecurityConfigurationDetail",
    "WifiWpa2EnterpriseSecurityConfigurationOverview",
    "WifiWpa2PersonalSecurityConfigurationDetail",
    "WifiWpa2PersonalSecurityConfigurationOverview",
    "WifiWpa2Wpa3EnterpriseSecurityConfigurationDetail",
    "WifiWpa2Wpa3EnterpriseSecurityConfigurationOverview",
    "WifiWpa2Wpa3PersonalSecurityConfigurationDetail",
    "WifiWpa2Wpa3PersonalSecurityConfigurationOverview",
    "WifiWpa3EnterpriseSecurityConfigurationDetail",
    "WifiWpa3EnterpriseSecurityConfigurationOverview",
    "WifiWpa3PersonalSecurityConfigurationDetail",
    "WifiWpa3PersonalSecurityConfigurationOverview",
]


class BlackoutScheduleConfiguration(ApiModel):
    """Blackout schedule configuration"""

    days: list[BlackoutScheduleConfigurationPerDay]


type BlackoutScheduleConfigurationPerDay = Annotated[
    Annotated[WifiBlackoutScheduleConfigurationPerAllDay, Tag("WifiBlackoutScheduleConfigurationPerAllDay")]
    | Annotated[
        WifiBlackoutScheduleConfigurationPerDayWithTimeRange,
        Tag("WifiBlackoutScheduleConfigurationPerDayWithTimeRange"),
    ]
    | Annotated[OtherBlackoutScheduleConfigurationPerDay, Tag("OtherBlackoutScheduleConfigurationPerDay")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "ALL_DAY": "WifiBlackoutScheduleConfigurationPerAllDay",
                "TIME_RANGE": "WifiBlackoutScheduleConfigurationPerDayWithTimeRange",
            },
            "OtherBlackoutScheduleConfigurationPerDay",
        )
    ),
]
"""Blackout schedule configuration per day: one of its variants, by `type`; `OtherBlackoutScheduleConfigurationPerDay` for one siteline doesn't know."""


type BroadcastingDeviceFilter = Annotated[
    Annotated[WifiDevicesFilter, Tag("WifiDevicesFilter")]
    | Annotated[WifiDeviceTagsFilter, Tag("WifiDeviceTagsFilter")]
    | Annotated[OtherBroadcastingDeviceFilter, Tag("OtherBroadcastingDeviceFilter")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"DEVICES": "WifiDevicesFilter", "DEVICE_TAGS": "WifiDeviceTagsFilter"},
            "OtherBroadcastingDeviceFilter",
        )
    ),
]
"""Broadcasting device filter: one of its variants, by `type`; `OtherBroadcastingDeviceFilter` for one siteline doesn't know."""


type DnsAssistanceConfiguration = Annotated[
    Annotated[WifiDnsAssistanceAutoConfiguration, Tag("WifiDnsAssistanceAutoConfiguration")]
    | Annotated[WifiDnsAssistanceManualConfiguration, Tag("WifiDnsAssistanceManualConfiguration")]
    | Annotated[OtherDnsAssistanceConfiguration, Tag("OtherDnsAssistanceConfiguration")],
    Discriminator(
        tag_of(
            "mode",
            "mode",
            {"AUTO": "WifiDnsAssistanceAutoConfiguration", "MANUAL": "WifiDnsAssistanceManualConfiguration"},
            "OtherDnsAssistanceConfiguration",
        )
    ),
]
"""DNS assistance configuration: one of its variants, by `mode`; `OtherDnsAssistanceConfiguration` for one siteline doesn't know."""


class IotOptimizedWifiBroadcastCreateUpdate(ApiModel):
    """IoT optimized WiFi broadcast create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IOT_OPTIMIZED"] = "IOT_OPTIMIZED"
    basic_data_rate_kbps_by_frequency_ghz: Annotated[
        WifiBasicDataRateConfiguration | None, Field(alias="basicDataRateKbpsByFrequencyGHz")
    ] = None
    blackout_schedule_configuration: Annotated[
        BlackoutScheduleConfiguration | None, Field(alias="blackoutScheduleConfiguration")
    ] = None
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    channel2g_locked_to6: Annotated[
        bool,
        Field(alias="channel2gLockedTo6", description="Locks 2.4GHz radio channel to 6 on all broadcasting devices"),
    ]
    client_filtering_policy: Annotated[
        WifiClientFilteringPolicy | None,
        Field(
            alias="clientFilteringPolicy",
            description="Client connection filtering policy. Allow/restrict access to the WiFi network based on client device MAC addresses.",
        ),
    ] = None
    client_isolation_enabled: Annotated[bool, Field(alias="clientIsolationEnabled")]
    dtim_period2g_locked_to3: Annotated[
        bool, Field(alias="dtimPeriod2gLockedTo3", description="Locks DTIM period to 3 for 2.4GHz radio")
    ]
    enabled: bool
    hide_name: Annotated[bool, Field(alias="hideName")]
    mdns_proxy_configuration: Annotated[MdnsFilteringConfiguration | None, Field(alias="mdnsProxyConfiguration")] = None
    multicast_filtering_policy: Annotated[MulticastFilteringPolicy | None, Field(alias="multicastFilteringPolicy")] = (
        None
    )
    multicast_to_unicast_conversion_enabled: Annotated[bool, Field(alias="multicastToUnicastConversionEnabled")]
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationDetail, Field(alias="securityConfiguration")]
    uapsd_enabled: Annotated[
        bool,
        Field(
            alias="uapsdEnabled",
            description="Indicates whether Unscheduled Automatic Power Save Delivery (U-APSD) is enabled",
        ),
    ]


class IotOptimizedWifiBroadcastDetail(ApiModel):
    """IoT optimized WiFi broadcast detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IOT_OPTIMIZED"] = "IOT_OPTIMIZED"
    basic_data_rate_kbps_by_frequency_ghz: Annotated[
        WifiBasicDataRateConfiguration | None, Field(alias="basicDataRateKbpsByFrequencyGHz")
    ] = None
    blackout_schedule_configuration: Annotated[
        BlackoutScheduleConfiguration | None, Field(alias="blackoutScheduleConfiguration")
    ] = None
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    channel2g_locked_to6: Annotated[
        bool,
        Field(alias="channel2gLockedTo6", description="Locks 2.4GHz radio channel to 6 on all broadcasting devices"),
    ]
    client_filtering_policy: Annotated[
        WifiClientFilteringPolicy | None,
        Field(
            alias="clientFilteringPolicy",
            description="Client connection filtering policy. Allow/restrict access to the WiFi network based on client device MAC addresses.",
        ),
    ] = None
    client_isolation_enabled: Annotated[bool, Field(alias="clientIsolationEnabled")]
    dtim_period2g_locked_to3: Annotated[
        bool, Field(alias="dtimPeriod2gLockedTo3", description="Locks DTIM period to 3 for 2.4GHz radio")
    ]
    enabled: bool
    hide_name: Annotated[bool, Field(alias="hideName")]
    id: UUID
    mdns_proxy_configuration: Annotated[MdnsFilteringConfiguration | None, Field(alias="mdnsProxyConfiguration")] = None
    metadata: UserOrDerivedOrOrchestratedEntityMetadata
    multicast_filtering_policy: Annotated[MulticastFilteringPolicy | None, Field(alias="multicastFilteringPolicy")] = (
        None
    )
    multicast_to_unicast_conversion_enabled: Annotated[bool, Field(alias="multicastToUnicastConversionEnabled")]
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationDetail, Field(alias="securityConfiguration")]
    uapsd_enabled: Annotated[
        bool,
        Field(
            alias="uapsdEnabled",
            description="Indicates whether Unscheduled Automatic Power Save Delivery (U-APSD) is enabled",
        ),
    ]


class IotOptimizedWifiBroadcastOverview(ApiModel):
    """IoT optimized WiFi broadcast overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IOT_OPTIMIZED"] = "IOT_OPTIMIZED"
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    enabled: bool
    id: UUID
    metadata: UserOrDerivedOrOrchestratedEntityMetadata
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationOverview, Field(alias="securityConfiguration")]


type MdnsFilteringConfiguration = Annotated[
    Annotated[WifiMdnsProxyAutoConfiguration, Tag("WifiMdnsProxyAutoConfiguration")]
    | Annotated[WifiMdnsProxyCustomConfiguration, Tag("WifiMdnsProxyCustomConfiguration")]
    | Annotated[OtherMdnsFilteringConfiguration, Tag("OtherMdnsFilteringConfiguration")],
    Discriminator(
        tag_of(
            "mode",
            "mode",
            {"AUTO": "WifiMdnsProxyAutoConfiguration", "CUSTOM": "WifiMdnsProxyCustomConfiguration"},
            "OtherMdnsFilteringConfiguration",
        )
    ),
]
"""mDNS filtering configuration: one of its variants, by `mode`; `OtherMdnsFilteringConfiguration` for one siteline doesn't know."""


type MdnsProxyPolicy = Annotated[
    Annotated[WifiMdnsProxyAllowPolicy, Tag("WifiMdnsProxyAllowPolicy")]
    | Annotated[WifiMdnsProxyBlockPolicy, Tag("WifiMdnsProxyBlockPolicy")]
    | Annotated[OtherMdnsProxyPolicy, Tag("OtherMdnsProxyPolicy")],
    Discriminator(
        tag_of(
            "action",
            "action",
            {"ALLOW": "WifiMdnsProxyAllowPolicy", "BLOCK": "WifiMdnsProxyBlockPolicy"},
            "OtherMdnsProxyPolicy",
        )
    ),
]
"""mDNS proxy policy: one of its variants, by `action`; `OtherMdnsProxyPolicy` for one siteline doesn't know."""


type MdnsService = Annotated[
    Annotated[WifiMdnsProxyCustomService, Tag("WifiMdnsProxyCustomService")]
    | Annotated[WifiMdnsProxyPredefinedService, Tag("WifiMdnsProxyPredefinedService")]
    | Annotated[OtherMdnsService, Tag("OtherMdnsService")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"CUSTOM": "WifiMdnsProxyCustomService", "PREDEFINED": "WifiMdnsProxyPredefinedService"},
            "OtherMdnsService",
        )
    ),
]
"""mDNS service: one of its variants, by `type`; `OtherMdnsService` for one siteline doesn't know."""


type MulticastFilteringPolicy = Annotated[
    Annotated[WifiMulticastFilteringAllowPolicy, Tag("WifiMulticastFilteringAllowPolicy")]
    | Annotated[WifiMulticastFilteringBlockPolicy, Tag("WifiMulticastFilteringBlockPolicy")]
    | Annotated[OtherMulticastFilteringPolicy, Tag("OtherMulticastFilteringPolicy")],
    Discriminator(
        tag_of(
            "action",
            "action",
            {"ALLOW": "WifiMulticastFilteringAllowPolicy", "BLOCK": "WifiMulticastFilteringBlockPolicy"},
            "OtherMulticastFilteringPolicy",
        )
    ),
]
"""Multicast filtering policy: one of its variants, by `action`; `OtherMulticastFilteringPolicy` for one siteline doesn't know."""


class OtherBlackoutScheduleConfigurationPerDay(ApiModel):
    """A variant of `BlackoutScheduleConfigurationPerDay` siteline doesn't know yet: its common fields."""

    day: Literal["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] | str
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["ALL_DAY", "TIME_RANGE"]}})]


class OtherBroadcastingDeviceFilter(ApiModel):
    """A variant of `BroadcastingDeviceFilter` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DEVICES", "DEVICE_TAGS"]}})]


class OtherDnsAssistanceConfiguration(ApiModel):
    """A variant of `DnsAssistanceConfiguration` siteline doesn't know yet: its common fields."""

    mode: Annotated[str, Field(json_schema_extra={"not": {"enum": ["AUTO", "MANUAL"]}})]


class OtherMdnsFilteringConfiguration(ApiModel):
    """A variant of `MdnsFilteringConfiguration` siteline doesn't know yet: its common fields."""

    mode: Annotated[str, Field(json_schema_extra={"not": {"enum": ["AUTO", "CUSTOM"]}})]


class OtherMdnsProxyPolicy(ApiModel):
    """A variant of `MdnsProxyPolicy` siteline doesn't know yet: its common fields."""

    action: Annotated[str, Field(json_schema_extra={"not": {"enum": ["ALLOW", "BLOCK"]}})]
    device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="deviceFilter",
            description="Defines the custom scope of devices that will filter Mdns. If null, the mDNS filtering will be added to all Access Point capable devices.",
        ),
    ] = None


class OtherMdnsService(ApiModel):
    """A variant of `MdnsService` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["CUSTOM", "PREDEFINED"]}})]


class OtherMulticastFilteringPolicy(ApiModel):
    """A variant of `MulticastFilteringPolicy` siteline doesn't know yet: its common fields."""

    action: Annotated[str, Field(json_schema_extra={"not": {"enum": ["ALLOW", "BLOCK"]}})]


class OtherWifiBroadcastCreateUpdate(ApiModel):
    """A variant of `WifiBroadcastCreateUpdate` siteline doesn't know yet: its common fields."""

    basic_data_rate_kbps_by_frequency_ghz: Annotated[
        WifiBasicDataRateConfiguration | None, Field(alias="basicDataRateKbpsByFrequencyGHz")
    ] = None
    blackout_schedule_configuration: Annotated[
        BlackoutScheduleConfiguration | None, Field(alias="blackoutScheduleConfiguration")
    ] = None
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    channel2g_locked_to6: Annotated[
        bool,
        Field(alias="channel2gLockedTo6", description="Locks 2.4GHz radio channel to 6 on all broadcasting devices"),
    ]
    client_filtering_policy: Annotated[
        WifiClientFilteringPolicy | None,
        Field(
            alias="clientFilteringPolicy",
            description="Client connection filtering policy. Allow/restrict access to the WiFi network based on client device MAC addresses.",
        ),
    ] = None
    client_isolation_enabled: Annotated[bool, Field(alias="clientIsolationEnabled")]
    dtim_period2g_locked_to3: Annotated[
        bool, Field(alias="dtimPeriod2gLockedTo3", description="Locks DTIM period to 3 for 2.4GHz radio")
    ]
    enabled: bool
    hide_name: Annotated[bool, Field(alias="hideName")]
    mdns_proxy_configuration: Annotated[MdnsFilteringConfiguration | None, Field(alias="mdnsProxyConfiguration")] = None
    multicast_filtering_policy: Annotated[MulticastFilteringPolicy | None, Field(alias="multicastFilteringPolicy")] = (
        None
    )
    multicast_to_unicast_conversion_enabled: Annotated[bool, Field(alias="multicastToUnicastConversionEnabled")]
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationDetail, Field(alias="securityConfiguration")]
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IOT_OPTIMIZED", "STANDARD"]}})]
    uapsd_enabled: Annotated[
        bool,
        Field(
            alias="uapsdEnabled",
            description="Indicates whether Unscheduled Automatic Power Save Delivery (U-APSD) is enabled",
        ),
    ]


class OtherWifiBroadcastDetails(ApiModel):
    """A variant of `WifiBroadcastDetails` siteline doesn't know yet: its common fields."""

    basic_data_rate_kbps_by_frequency_ghz: Annotated[
        WifiBasicDataRateConfiguration | None, Field(alias="basicDataRateKbpsByFrequencyGHz")
    ] = None
    blackout_schedule_configuration: Annotated[
        BlackoutScheduleConfiguration | None, Field(alias="blackoutScheduleConfiguration")
    ] = None
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    channel2g_locked_to6: Annotated[
        bool,
        Field(alias="channel2gLockedTo6", description="Locks 2.4GHz radio channel to 6 on all broadcasting devices"),
    ]
    client_filtering_policy: Annotated[
        WifiClientFilteringPolicy | None,
        Field(
            alias="clientFilteringPolicy",
            description="Client connection filtering policy. Allow/restrict access to the WiFi network based on client device MAC addresses.",
        ),
    ] = None
    client_isolation_enabled: Annotated[bool, Field(alias="clientIsolationEnabled")]
    dtim_period2g_locked_to3: Annotated[
        bool, Field(alias="dtimPeriod2gLockedTo3", description="Locks DTIM period to 3 for 2.4GHz radio")
    ]
    enabled: bool
    hide_name: Annotated[bool, Field(alias="hideName")]
    id: UUID
    mdns_proxy_configuration: Annotated[MdnsFilteringConfiguration | None, Field(alias="mdnsProxyConfiguration")] = None
    metadata: UserOrDerivedOrOrchestratedEntityMetadata
    multicast_filtering_policy: Annotated[MulticastFilteringPolicy | None, Field(alias="multicastFilteringPolicy")] = (
        None
    )
    multicast_to_unicast_conversion_enabled: Annotated[bool, Field(alias="multicastToUnicastConversionEnabled")]
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationDetail, Field(alias="securityConfiguration")]
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IOT_OPTIMIZED", "STANDARD"]}})]
    uapsd_enabled: Annotated[
        bool,
        Field(
            alias="uapsdEnabled",
            description="Indicates whether Unscheduled Automatic Power Save Delivery (U-APSD) is enabled",
        ),
    ]


class OtherWifiBroadcastOverview(ApiModel):
    """A variant of `WifiBroadcastOverview` siteline doesn't know yet: its common fields."""

    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    enabled: bool
    id: UUID
    metadata: UserOrDerivedOrOrchestratedEntityMetadata
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationOverview, Field(alias="securityConfiguration")]
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["IOT_OPTIMIZED", "STANDARD"]}})]


class OtherWifiHotspotConfiguration(ApiModel):
    """A variant of `WifiHotspotConfiguration` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["CAPTIVE_PORTAL", "PASSPOINT"]}})]


class OtherWifiNetworkReference(ApiModel):
    """A variant of `WifiNetworkReference` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["NATIVE", "SPECIFIC"]}})]


class OtherWifiRadiusNasIdConfiguration(ApiModel):
    """A variant of `WifiRadiusNasIdConfiguration` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["DERIVED", "USER_DEFINED"]}})]


class OtherWifiSecurityConfigurationDetail(ApiModel):
    """A variant of `WifiSecurityConfigurationDetail` siteline doesn't know yet: its common fields."""

    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "OPEN",
                        "WPA2_ENTERPRISE",
                        "WPA2_PERSONAL",
                        "WPA2_WPA3_ENTERPRISE",
                        "WPA2_WPA3_PERSONAL",
                        "WPA3_ENTERPRISE",
                        "WPA3_PERSONAL",
                    ]
                }
            }
        ),
    ]


class OtherWifiSecurityConfigurationOverview(ApiModel):
    """A variant of `WifiSecurityConfigurationOverview` siteline doesn't know yet: its common fields."""

    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "OPEN",
                        "WPA2_ENTERPRISE",
                        "WPA2_PERSONAL",
                        "WPA2_WPA3_ENTERPRISE",
                        "WPA2_WPA3_PERSONAL",
                        "WPA3_ENTERPRISE",
                        "WPA3_PERSONAL",
                    ]
                }
            }
        ),
    ]


class StandardWifiBroadcastCreateUpdate(ApiModel):
    """Standard WiFi broadcast create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["STANDARD"] = "STANDARD"
    advertise_device_name: Annotated[
        bool,
        Field(
            alias="advertiseDeviceName", description="Indicates whether the device name is advertised in beacon frames."
        ),
    ]
    arp_proxy_enabled: Annotated[bool, Field(alias="arpProxyEnabled")]
    band_steering_enabled: Annotated[bool | None, Field(alias="bandSteeringEnabled")] = None
    basic_data_rate_kbps_by_frequency_ghz: Annotated[
        WifiBasicDataRateConfiguration | None, Field(alias="basicDataRateKbpsByFrequencyGHz")
    ] = None
    blackout_schedule_configuration: Annotated[
        BlackoutScheduleConfiguration | None, Field(alias="blackoutScheduleConfiguration")
    ] = None
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    broadcasting_frequencies_ghz: Annotated[list[float], Field(alias="broadcastingFrequenciesGHz")]
    bss_transition_enabled: Annotated[bool, Field(alias="bssTransitionEnabled")]
    channel2g_locked_to6: Annotated[
        bool,
        Field(alias="channel2gLockedTo6", description="Locks 2.4GHz radio channel to 6 on all broadcasting devices"),
    ]
    client_filtering_policy: Annotated[
        WifiClientFilteringPolicy | None,
        Field(
            alias="clientFilteringPolicy",
            description="Client connection filtering policy. Allow/restrict access to the WiFi network based on client device MAC addresses.",
        ),
    ] = None
    client_isolation_enabled: Annotated[bool, Field(alias="clientIsolationEnabled")]
    dns_assistance_configuration: Annotated[
        DnsAssistanceConfiguration | None, Field(alias="dnsAssistanceConfiguration")
    ] = None
    dtim_period2g_locked_to3: Annotated[
        bool, Field(alias="dtimPeriod2gLockedTo3", description="Locks DTIM period to 3 for 2.4GHz radio")
    ]
    dtim_period_by_frequency_ghz_override: Annotated[
        WifiDtimPeriodConfiguration | None, Field(alias="dtimPeriodByFrequencyGHzOverride")
    ] = None
    enabled: bool
    handoff_suggestions_configuration: Annotated[
        WifiHandoffSuggestionsConfiguration | None,
        Field(
            alias="handoffSuggestionsConfiguration",
            description="Suggests low-signal clients to roam to a better access point. If null, then it is disabled.",
        ),
    ] = None
    hide_name: Annotated[bool, Field(alias="hideName")]
    hotspot_configuration: Annotated[WifiHotspotConfiguration | None, Field(alias="hotspotConfiguration")] = None
    mdns_proxy_configuration: Annotated[MdnsFilteringConfiguration | None, Field(alias="mdnsProxyConfiguration")] = None
    mlo_enabled: Annotated[bool | None, Field(alias="mloEnabled")] = None
    multicast_filtering_policy: Annotated[MulticastFilteringPolicy | None, Field(alias="multicastFilteringPolicy")] = (
        None
    )
    multicast_to_unicast_conversion_enabled: Annotated[bool, Field(alias="multicastToUnicastConversionEnabled")]
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationDetail, Field(alias="securityConfiguration")]
    uapsd_enabled: Annotated[
        bool,
        Field(
            alias="uapsdEnabled",
            description="Indicates whether Unscheduled Automatic Power Save Delivery (U-APSD) is enabled",
        ),
    ]


class StandardWifiBroadcastDetail(ApiModel):
    """Standard WiFi broadcast detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["STANDARD"] = "STANDARD"
    advertise_device_name: Annotated[
        bool,
        Field(
            alias="advertiseDeviceName", description="Indicates whether the device name is advertised in beacon frames."
        ),
    ]
    arp_proxy_enabled: Annotated[bool, Field(alias="arpProxyEnabled")]
    band_steering_enabled: Annotated[bool | None, Field(alias="bandSteeringEnabled")] = None
    basic_data_rate_kbps_by_frequency_ghz: Annotated[
        WifiBasicDataRateConfiguration | None, Field(alias="basicDataRateKbpsByFrequencyGHz")
    ] = None
    blackout_schedule_configuration: Annotated[
        BlackoutScheduleConfiguration | None, Field(alias="blackoutScheduleConfiguration")
    ] = None
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    broadcasting_frequencies_ghz: Annotated[list[float], Field(alias="broadcastingFrequenciesGHz")]
    bss_transition_enabled: Annotated[bool, Field(alias="bssTransitionEnabled")]
    channel2g_locked_to6: Annotated[
        bool,
        Field(alias="channel2gLockedTo6", description="Locks 2.4GHz radio channel to 6 on all broadcasting devices"),
    ]
    client_filtering_policy: Annotated[
        WifiClientFilteringPolicy | None,
        Field(
            alias="clientFilteringPolicy",
            description="Client connection filtering policy. Allow/restrict access to the WiFi network based on client device MAC addresses.",
        ),
    ] = None
    client_isolation_enabled: Annotated[bool, Field(alias="clientIsolationEnabled")]
    dns_assistance_configuration: Annotated[
        DnsAssistanceConfiguration | None, Field(alias="dnsAssistanceConfiguration")
    ] = None
    dtim_period2g_locked_to3: Annotated[
        bool, Field(alias="dtimPeriod2gLockedTo3", description="Locks DTIM period to 3 for 2.4GHz radio")
    ]
    dtim_period_by_frequency_ghz_override: Annotated[
        WifiDtimPeriodConfiguration | None, Field(alias="dtimPeriodByFrequencyGHzOverride")
    ] = None
    enabled: bool
    handoff_suggestions_configuration: Annotated[
        WifiHandoffSuggestionsConfiguration | None,
        Field(
            alias="handoffSuggestionsConfiguration",
            description="Suggests low-signal clients to roam to a better access point. If null, then it is disabled.",
        ),
    ] = None
    hide_name: Annotated[bool, Field(alias="hideName")]
    hotspot_configuration: Annotated[WifiHotspotConfiguration | None, Field(alias="hotspotConfiguration")] = None
    id: UUID
    mdns_proxy_configuration: Annotated[MdnsFilteringConfiguration | None, Field(alias="mdnsProxyConfiguration")] = None
    metadata: UserOrDerivedOrOrchestratedEntityMetadata
    mlo_enabled: Annotated[bool | None, Field(alias="mloEnabled")] = None
    multicast_filtering_policy: Annotated[MulticastFilteringPolicy | None, Field(alias="multicastFilteringPolicy")] = (
        None
    )
    multicast_to_unicast_conversion_enabled: Annotated[bool, Field(alias="multicastToUnicastConversionEnabled")]
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationDetail, Field(alias="securityConfiguration")]
    uapsd_enabled: Annotated[
        bool,
        Field(
            alias="uapsdEnabled",
            description="Indicates whether Unscheduled Automatic Power Save Delivery (U-APSD) is enabled",
        ),
    ]


class StandardWifiBroadcastOverview(ApiModel):
    """Standard WiFi broadcast overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["STANDARD"] = "STANDARD"
    broadcasting_device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="broadcastingDeviceFilter",
            description="Defines the custom scope of devices that will broadcast this WiFi network. If null, the WiFi network will be broadcast by all Access Point capable devices.",
        ),
    ] = None
    broadcasting_frequencies_ghz: Annotated[list[float], Field(alias="broadcastingFrequenciesGHz")]
    enabled: bool
    hotspot_configuration: Annotated[WifiHotspotConfigurationOverview | None, Field(alias="hotspotConfiguration")] = (
        None
    )
    id: UUID
    metadata: UserOrDerivedOrOrchestratedEntityMetadata
    name: str
    network: WifiNetworkReference | None = None
    security_configuration: Annotated[WifiSecurityConfigurationOverview, Field(alias="securityConfiguration")]


class WifiBasicDataRateConfiguration(ApiModel):
    """WiFi basic data rate configuration"""

    ghz_2_4: Annotated[
        Literal[1000, 2000, 5500, 6000, 9000, 11000, 12000, 24000] | int,
        Field(
            alias="2.4",
            description="The 2.4 GHz band's lowest data rate clients must support, in kbps: 6000 is 6 Mbps.",
        ),
    ]
    ghz_5: Annotated[
        Literal[6000, 9000, 12000, 24000] | int,
        Field(
            alias="5", description="The 5 GHz band's lowest data rate clients must support, in kbps: 6000 is 6 Mbps."
        ),
    ]


class WifiBlackoutScheduleConfigurationPerAllDay(ApiModel):
    """WiFi blackout schedule configuration per all day"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["ALL_DAY"] = "ALL_DAY"
    day: Literal["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] | str


class WifiBlackoutScheduleConfigurationPerDayWithTimeRange(ApiModel):
    """WiFi blackout schedule configuration per day with time range"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TIME_RANGE"] = "TIME_RANGE"
    day: Literal["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] | str
    time_ranges: Annotated[list[WifiBlackoutScheduleConfigurationTimeRange], Field(alias="timeRanges")]


class WifiBlackoutScheduleConfigurationTimeRange(ApiModel):
    """WiFi blackout schedule configuration time range"""

    end_time: Annotated[str, Field(alias="endTime", description="End time in 24-hour format (HH:mm)")]
    start_time: Annotated[str, Field(alias="startTime", description="Start time in 24-hour format (HH:mm)")]


type WifiBroadcastCreateUpdate = Annotated[
    Annotated[IotOptimizedWifiBroadcastCreateUpdate, Tag("IotOptimizedWifiBroadcastCreateUpdate")]
    | Annotated[StandardWifiBroadcastCreateUpdate, Tag("StandardWifiBroadcastCreateUpdate")]
    | Annotated[OtherWifiBroadcastCreateUpdate, Tag("OtherWifiBroadcastCreateUpdate")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"IOT_OPTIMIZED": "IotOptimizedWifiBroadcastCreateUpdate", "STANDARD": "StandardWifiBroadcastCreateUpdate"},
            "OtherWifiBroadcastCreateUpdate",
        )
    ),
]
"""WiFi broadcast create update: one of its variants, by `type`; `OtherWifiBroadcastCreateUpdate` for one siteline doesn't know."""


type WifiBroadcastDetails = Annotated[
    Annotated[IotOptimizedWifiBroadcastDetail, Tag("IotOptimizedWifiBroadcastDetail")]
    | Annotated[StandardWifiBroadcastDetail, Tag("StandardWifiBroadcastDetail")]
    | Annotated[OtherWifiBroadcastDetails, Tag("OtherWifiBroadcastDetails")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"IOT_OPTIMIZED": "IotOptimizedWifiBroadcastDetail", "STANDARD": "StandardWifiBroadcastDetail"},
            "OtherWifiBroadcastDetails",
        )
    ),
]
"""WiFi broadcast details: one of its variants, by `type`; `OtherWifiBroadcastDetails` for one siteline doesn't know."""


type WifiBroadcastOverview = Annotated[
    Annotated[IotOptimizedWifiBroadcastOverview, Tag("IotOptimizedWifiBroadcastOverview")]
    | Annotated[StandardWifiBroadcastOverview, Tag("StandardWifiBroadcastOverview")]
    | Annotated[OtherWifiBroadcastOverview, Tag("OtherWifiBroadcastOverview")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"IOT_OPTIMIZED": "IotOptimizedWifiBroadcastOverview", "STANDARD": "StandardWifiBroadcastOverview"},
            "OtherWifiBroadcastOverview",
        )
    ),
]
"""WiFi broadcast overview: one of its variants, by `type`; `OtherWifiBroadcastOverview` for one siteline doesn't know."""


class WifiCaptivePortalConfigurationDetail(ApiModel):
    """WiFi captive portal configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["CAPTIVE_PORTAL"] = "CAPTIVE_PORTAL"


class WifiClientFilteringPolicy(ApiModel):
    """WiFi client filtering policy"""

    action: Literal["ALLOW", "BLOCK"] | str
    mac_address_filter: Annotated[list[str], Field(alias="macAddressFilter")]


class WifiDerivedNasId(ApiModel):
    """WiFi derived NAS ID"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DERIVED"] = "DERIVED"
    source: Literal["DEVICE_MAC_ADDRESS", "DEVICE_NAME", "SITE_NAME", "BSSID"] | str


class WifiDeviceTagsFilter(ApiModel):
    """WiFi device tags filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DEVICE_TAGS"] = "DEVICE_TAGS"
    device_tag_ids: Annotated[list[UUID], Field(alias="deviceTagIds")]


class WifiDevicesFilter(ApiModel):
    """WiFi devices filter"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DEVICES"] = "DEVICES"
    device_ids: Annotated[
        list[UUID],
        Field(
            alias="deviceIds",
            description="List of Access Point capable device IDs to which the WiFi broadcast applies.",
        ),
    ]


class WifiDnsAssistanceAutoConfiguration(ApiModel):
    """WiFi DNS assistance auto configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["AUTO"] = "AUTO"


class WifiDnsAssistanceManualConfiguration(ApiModel):
    """WiFi DNS assistance manual configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["MANUAL"] = "MANUAL"
    servers: list[str]


class WifiDtimPeriodConfiguration(ApiModel):
    """WiFi DTIM period configuration"""

    ghz_2_4: Annotated[
        int,
        Field(alias="2.4", description="DTIM period for 2.4GHz band must be 3 when dtimPeriod2gLockedTo3 is enabled."),
    ]
    ghz_5: Annotated[int, Field(alias="5")]
    ghz_6: Annotated[int, Field(alias="6")]


class WifiEnterpriseRadiusConfiguration(ApiModel):
    """WiFi enterprise RADIUS configuration"""

    mac_authentication_configuration: Annotated[
        WifiRadiusMacAuthenticationConfiguration | None, Field(alias="macAuthenticationConfiguration")
    ] = None
    nas_id: Annotated[WifiRadiusNasIdConfiguration, Field(alias="nasId")]
    profile_id: Annotated[UUID, Field(alias="profileId")]


class WifiHandoffSuggestionsConfiguration(ApiModel):
    """WiFi handoff suggestions configuration"""

    band5_ghz_rssi_threshold: Annotated[
        int | None,
        Field(
            alias="band5GHzRssiThreshold",
            description="RSSI threshold (dBm) for the 5 GHz band. If null, then it is disabled.",
        ),
    ] = None
    band6_ghz_rssi_threshold: Annotated[
        int | None,
        Field(
            alias="band6GHzRssiThreshold",
            description="RSSI threshold (dBm) for the 6 GHz band. If null, then it is disabled.",
        ),
    ] = None


type WifiHotspotConfiguration = Annotated[
    Annotated[WifiCaptivePortalConfigurationDetail, Tag("WifiCaptivePortalConfigurationDetail")]
    | Annotated[WifiPasspointConfigurationDetail, Tag("WifiPasspointConfigurationDetail")]
    | Annotated[OtherWifiHotspotConfiguration, Tag("OtherWifiHotspotConfiguration")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"CAPTIVE_PORTAL": "WifiCaptivePortalConfigurationDetail", "PASSPOINT": "WifiPasspointConfigurationDetail"},
            "OtherWifiHotspotConfiguration",
        )
    ),
]
"""WiFi hotspot configuration: one of its variants, by `type`; `OtherWifiHotspotConfiguration` for one siteline doesn't know."""


class WifiHotspotConfigurationOverview(ApiModel):
    """WiFi hotspot configuration overview"""

    type: Literal["CAPTIVE_PORTAL", "PASSPOINT"] | str


class WifiMdnsProxyAllowPolicy(ApiModel):
    """WiFi mDNS proxy allow policy"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["ALLOW"] = "ALLOW"
    bridging_network_ids: Annotated[list[UUID] | None, Field(alias="bridgingNetworkIds")] = None
    device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="deviceFilter",
            description="Defines the custom scope of devices that will filter Mdns. If null, the mDNS filtering will be added to all Access Point capable devices.",
        ),
    ] = None
    service_filter: Annotated[list[MdnsService] | None, Field(alias="serviceFilter")] = None


class WifiMdnsProxyAutoConfiguration(ApiModel):
    """WiFi mDNS proxy auto configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["AUTO"] = "AUTO"


class WifiMdnsProxyBlockPolicy(ApiModel):
    """WiFi mDNS proxy block policy"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["BLOCK"] = "BLOCK"
    device_filter: Annotated[
        BroadcastingDeviceFilter | None,
        Field(
            alias="deviceFilter",
            description="Defines the custom scope of devices that will filter Mdns. If null, the mDNS filtering will be added to all Access Point capable devices.",
        ),
    ] = None


class WifiMdnsProxyCustomConfiguration(ApiModel):
    """WiFi mDNS proxy custom configuration"""

    _tags: ClassVar[tuple[str, ...]] = ("mode",)

    mode: Literal["CUSTOM"] = "CUSTOM"
    policies: list[MdnsProxyPolicy]


class WifiMdnsProxyCustomService(ApiModel):
    """WiFi mDNS proxy custom service"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["CUSTOM"] = "CUSTOM"
    name: str
    type_domain: Annotated[str, Field(alias="typeDomain")]


class WifiMdnsProxyPredefinedService(ApiModel):
    """WiFi mDNS proxy predefined service"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PREDEFINED"] = "PREDEFINED"
    name: (
        Literal[
            "AMAZON_DEVICES",
            "ANDROID_TV_REMOTE",
            "APPLE_AIR_DROP",
            "APPLE_AIR_PLAY",
            "APPLE_FILE_SHARING",
            "APPLE_ICHAT",
            "APPLE_ITUNES",
            "AQARA",
            "BOSE",
            "DNS_SERVICE_DISCOVERY",
            "FTP_SERVERS",
            "GOOGLE_CHROMECAST",
            "HOMEKIT",
            "MATTER_NETWORK",
            "PHILIPS_HUE",
            "PRINTERS",
            "ROKU",
            "SCANNERS",
            "SHELLY",
            "SONOS",
            "SPOTIFY_CONNECT",
            "SSH_SERVERS",
            "TIME_CAPSULE",
            "WEB_SERVERS",
            "WINDOWS_FILE_SHARING_SAMBA",
        ]
        | str
    )


class WifiMulticastFilteringAllowPolicy(ApiModel):
    """WiFi multicast filtering allow policy"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["ALLOW"] = "ALLOW"
    source_mac_address_filter: Annotated[
        list[str],
        Field(
            alias="sourceMacAddressFilter",
            description="List of multicast source MAC addresses allowed. Multicast traffic from gateways is always allowed.",
        ),
    ]


class WifiMulticastFilteringBlockPolicy(ApiModel):
    """WiFi multicast filtering block policy"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["BLOCK"] = "BLOCK"


class WifiNativeNetwork(ApiModel):
    """WiFi native network"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["NATIVE"] = "NATIVE"


type WifiNetworkReference = Annotated[
    Annotated[WifiNativeNetwork, Tag("WifiNativeNetwork")]
    | Annotated[WifiSpecificNetwork, Tag("WifiSpecificNetwork")]
    | Annotated[OtherWifiNetworkReference, Tag("OtherWifiNetworkReference")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"NATIVE": "WifiNativeNetwork", "SPECIFIC": "WifiSpecificNetwork"},
            "OtherWifiNetworkReference",
        )
    ),
]
"""WiFi network reference: one of its variants, by `type`; `OtherWifiNetworkReference` for one siteline doesn't know."""


class WifiNonEnterpriseRadiusConfiguration(ApiModel):
    """WiFi non enterprise RADIUS configuration"""

    mac_authentication_configuration: Annotated[
        WifiRadiusMacAuthenticationConfiguration, Field(alias="macAuthenticationConfiguration")
    ]
    nas_id: Annotated[WifiRadiusNasIdConfiguration, Field(alias="nasId")]
    profile_id: Annotated[UUID, Field(alias="profileId")]


class WifiOpenSecurityConfigurationDetail(ApiModel):
    """WiFi open security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["OPEN"] = "OPEN"
    encryption: Annotated[
        Literal["ENHANCED_OPEN", "ENHANCED_OPEN_WITH_TRANSITION"] | str | None,
        Field(description="Encryption mode for open security. If null, plain open with no encryption."),
    ] = None
    radius_configuration: Annotated[WifiNonEnterpriseRadiusConfiguration | None, Field(alias="radiusConfiguration")] = (
        None
    )


class WifiOpenSecurityConfigurationOverview(ApiModel):
    """WiFi open security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["OPEN"] = "OPEN"


class WifiPasspointConfigurationDetail(ApiModel):
    """WiFi passpoint configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["PASSPOINT"] = "PASSPOINT"


class WifiPresharedKey(ApiModel):
    """WiFi preshared key"""

    network: WifiNetworkReference
    passphrase: Secret


class WifiRadiusMacAuthenticationConfiguration(ApiModel):
    """WiFi RADIUS MAC authentication configuration"""

    mac_address_format: Annotated[
        Literal[
            "UPPERCASE_NOT_SEPARATED",
            "UPPERCASE_DASH_SEPARATED",
            "UPPERCASE_COLON_SEPARATED",
            "LOWERCASE_NOT_SEPARATED",
            "LOWERCASE_COLON_SEPARATED",
            "LOWERCASE_DASH_SEPARATED",
        ]
        | str,
        Field(alias="macAddressFormat"),
    ]


type WifiRadiusNasIdConfiguration = Annotated[
    Annotated[WifiDerivedNasId, Tag("WifiDerivedNasId")]
    | Annotated[WifiUserDefinedNasId, Tag("WifiUserDefinedNasId")]
    | Annotated[OtherWifiRadiusNasIdConfiguration, Tag("OtherWifiRadiusNasIdConfiguration")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"DERIVED": "WifiDerivedNasId", "USER_DEFINED": "WifiUserDefinedNasId"},
            "OtherWifiRadiusNasIdConfiguration",
        )
    ),
]
"""WiFi RADIUS NAS ID configuration: one of its variants, by `type`; `OtherWifiRadiusNasIdConfiguration` for one siteline doesn't know."""


class WifiSaeConfiguration(ApiModel):
    """WiFi SAE configuration"""

    anticlogging_threshold_seconds: Annotated[int, Field(alias="anticloggingThresholdSeconds")]
    sync_time_seconds: Annotated[int, Field(alias="syncTimeSeconds")]


type WifiSecurityConfigurationDetail = Annotated[
    Annotated[WifiOpenSecurityConfigurationDetail, Tag("WifiOpenSecurityConfigurationDetail")]
    | Annotated[WifiWpa2EnterpriseSecurityConfigurationDetail, Tag("WifiWpa2EnterpriseSecurityConfigurationDetail")]
    | Annotated[WifiWpa2PersonalSecurityConfigurationDetail, Tag("WifiWpa2PersonalSecurityConfigurationDetail")]
    | Annotated[
        WifiWpa2Wpa3EnterpriseSecurityConfigurationDetail, Tag("WifiWpa2Wpa3EnterpriseSecurityConfigurationDetail")
    ]
    | Annotated[WifiWpa2Wpa3PersonalSecurityConfigurationDetail, Tag("WifiWpa2Wpa3PersonalSecurityConfigurationDetail")]
    | Annotated[WifiWpa3EnterpriseSecurityConfigurationDetail, Tag("WifiWpa3EnterpriseSecurityConfigurationDetail")]
    | Annotated[WifiWpa3PersonalSecurityConfigurationDetail, Tag("WifiWpa3PersonalSecurityConfigurationDetail")]
    | Annotated[OtherWifiSecurityConfigurationDetail, Tag("OtherWifiSecurityConfigurationDetail")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "OPEN": "WifiOpenSecurityConfigurationDetail",
                "WPA2_ENTERPRISE": "WifiWpa2EnterpriseSecurityConfigurationDetail",
                "WPA2_PERSONAL": "WifiWpa2PersonalSecurityConfigurationDetail",
                "WPA2_WPA3_ENTERPRISE": "WifiWpa2Wpa3EnterpriseSecurityConfigurationDetail",
                "WPA2_WPA3_PERSONAL": "WifiWpa2Wpa3PersonalSecurityConfigurationDetail",
                "WPA3_ENTERPRISE": "WifiWpa3EnterpriseSecurityConfigurationDetail",
                "WPA3_PERSONAL": "WifiWpa3PersonalSecurityConfigurationDetail",
            },
            "OtherWifiSecurityConfigurationDetail",
        )
    ),
]
"""WiFi security configuration detail: one of its variants, by `type`; `OtherWifiSecurityConfigurationDetail` for one siteline doesn't know."""


type WifiSecurityConfigurationOverview = Annotated[
    Annotated[WifiOpenSecurityConfigurationOverview, Tag("WifiOpenSecurityConfigurationOverview")]
    | Annotated[WifiWpa2EnterpriseSecurityConfigurationOverview, Tag("WifiWpa2EnterpriseSecurityConfigurationOverview")]
    | Annotated[WifiWpa2PersonalSecurityConfigurationOverview, Tag("WifiWpa2PersonalSecurityConfigurationOverview")]
    | Annotated[
        WifiWpa2Wpa3EnterpriseSecurityConfigurationOverview, Tag("WifiWpa2Wpa3EnterpriseSecurityConfigurationOverview")
    ]
    | Annotated[
        WifiWpa2Wpa3PersonalSecurityConfigurationOverview, Tag("WifiWpa2Wpa3PersonalSecurityConfigurationOverview")
    ]
    | Annotated[WifiWpa3EnterpriseSecurityConfigurationOverview, Tag("WifiWpa3EnterpriseSecurityConfigurationOverview")]
    | Annotated[WifiWpa3PersonalSecurityConfigurationOverview, Tag("WifiWpa3PersonalSecurityConfigurationOverview")]
    | Annotated[OtherWifiSecurityConfigurationOverview, Tag("OtherWifiSecurityConfigurationOverview")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "OPEN": "WifiOpenSecurityConfigurationOverview",
                "WPA2_ENTERPRISE": "WifiWpa2EnterpriseSecurityConfigurationOverview",
                "WPA2_PERSONAL": "WifiWpa2PersonalSecurityConfigurationOverview",
                "WPA2_WPA3_ENTERPRISE": "WifiWpa2Wpa3EnterpriseSecurityConfigurationOverview",
                "WPA2_WPA3_PERSONAL": "WifiWpa2Wpa3PersonalSecurityConfigurationOverview",
                "WPA3_ENTERPRISE": "WifiWpa3EnterpriseSecurityConfigurationOverview",
                "WPA3_PERSONAL": "WifiWpa3PersonalSecurityConfigurationOverview",
            },
            "OtherWifiSecurityConfigurationOverview",
        )
    ),
]
"""WiFi security configuration overview: one of its variants, by `type`; `OtherWifiSecurityConfigurationOverview` for one siteline doesn't know."""


class WifiSpecificNetwork(ApiModel):
    """WiFi specific network"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SPECIFIC"] = "SPECIFIC"
    network_id: Annotated[UUID, Field(alias="networkId")]


class WifiUserDefinedNasId(ApiModel):
    """WiFi user defined NAS ID"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["USER_DEFINED"] = "USER_DEFINED"
    value: str


class WifiWpa2EnterpriseSecurityConfigurationDetail(ApiModel):
    """WiFi WPA2 enterprise security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_ENTERPRISE"] = "WPA2_ENTERPRISE"
    coa_enabled: Annotated[
        bool, Field(alias="coaEnabled", description="Indicates whether Change of Authorization (COA) is enabled")
    ]
    fast_roaming_enabled: Annotated[
        bool | None,
        Field(
            alias="fastRoamingEnabled",
            description="Fast roaming enabled flag. This feature is not available for IoT configuration.",
        ),
    ] = None
    group_rekey_interval_seconds: Annotated[
        int | None,
        Field(
            alias="groupRekeyIntervalSeconds",
            description="Group rekey interval in seconds. Sets how often connected device groups are assigned a new key. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    pmf_mode: Annotated[
        Literal["REQUIRED", "OPTIONAL"] | str | None,
        Field(
            alias="pmfMode",
            description="Protected Management Frames mode. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    radius_configuration: Annotated[WifiEnterpriseRadiusConfiguration, Field(alias="radiusConfiguration")]


class WifiWpa2EnterpriseSecurityConfigurationOverview(ApiModel):
    """WiFi WPA2 enterprise security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_ENTERPRISE"] = "WPA2_ENTERPRISE"


class WifiWpa2PersonalSecurityConfigurationDetail(ApiModel):
    """WiFi WPA2 personal security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_PERSONAL"] = "WPA2_PERSONAL"
    fast_roaming_enabled: Annotated[
        bool | None,
        Field(
            alias="fastRoamingEnabled",
            description="Fast roaming enabled flag. This feature is not available for IoT configuration.",
        ),
    ] = None
    group_rekey_interval_seconds: Annotated[
        int | None,
        Field(
            alias="groupRekeyIntervalSeconds",
            description="Group rekey interval in seconds. Sets how often connected device groups are assigned a new key. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    passphrase: Secret | None = None
    pmf_mode: Annotated[
        Literal["REQUIRED", "OPTIONAL"] | str | None,
        Field(
            alias="pmfMode",
            description="Protected Management Frames mode. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    preshared_keys: Annotated[list[WifiPresharedKey] | None, Field(alias="presharedKeys")] = None
    radius_configuration: Annotated[WifiNonEnterpriseRadiusConfiguration | None, Field(alias="radiusConfiguration")] = (
        None
    )


class WifiWpa2PersonalSecurityConfigurationOverview(ApiModel):
    """WiFi WPA2 personal security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_PERSONAL"] = "WPA2_PERSONAL"
    preshared_key_network_ids: Annotated[list[WifiNetworkReference] | None, Field(alias="presharedKeyNetworkIds")] = (
        None
    )


class WifiWpa2Wpa3EnterpriseSecurityConfigurationDetail(ApiModel):
    """WiFi WPA2 WPA3 enterprise security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_WPA3_ENTERPRISE"] = "WPA2_WPA3_ENTERPRISE"
    coa_enabled: Annotated[
        bool, Field(alias="coaEnabled", description="Indicates whether Change of Authorization (COA) is enabled")
    ]
    fast_roaming_enabled: Annotated[
        bool | None,
        Field(
            alias="fastRoamingEnabled",
            description="Fast roaming enabled flag. This feature is not available for IoT configuration.",
        ),
    ] = None
    group_rekey_interval_seconds: Annotated[
        int | None,
        Field(
            alias="groupRekeyIntervalSeconds",
            description="Group rekey interval in seconds. Sets how often connected device groups are assigned a new key. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    pmf_mode: Annotated[
        Literal["REQUIRED", "OPTIONAL"] | str,
        Field(
            alias="pmfMode",
            description="Protected Management Frames mode. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ]
    radius_configuration: Annotated[WifiEnterpriseRadiusConfiguration, Field(alias="radiusConfiguration")]
    wpa3_fast_roaming_enabled: Annotated[
        bool,
        Field(
            alias="wpa3FastRoamingEnabled",
            description="WPA3 fast roaming can be enabled only if the default fast roaming is enabled",
        ),
    ]


class WifiWpa2Wpa3EnterpriseSecurityConfigurationOverview(ApiModel):
    """WiFi WPA2 WPA3 enterprise security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_WPA3_ENTERPRISE"] = "WPA2_WPA3_ENTERPRISE"


class WifiWpa2Wpa3PersonalSecurityConfigurationDetail(ApiModel):
    """WiFi WPA2 WPA3 personal security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_WPA3_PERSONAL"] = "WPA2_WPA3_PERSONAL"
    fast_roaming_enabled: Annotated[
        bool | None,
        Field(
            alias="fastRoamingEnabled",
            description="Fast roaming enabled flag. This feature is not available for IoT configuration.",
        ),
    ] = None
    group_rekey_interval_seconds: Annotated[
        int | None,
        Field(
            alias="groupRekeyIntervalSeconds",
            description="Group rekey interval in seconds. Sets how often connected device groups are assigned a new key. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    passphrase: Secret
    pmf_mode: Annotated[
        Literal["REQUIRED", "OPTIONAL"] | str,
        Field(
            alias="pmfMode",
            description="Protected Management Frames mode. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ]
    radius_configuration: Annotated[WifiNonEnterpriseRadiusConfiguration | None, Field(alias="radiusConfiguration")] = (
        None
    )
    sae_configuration: Annotated[
        WifiSaeConfiguration,
        Field(alias="saeConfiguration", description="Configuration for SAE (Simultaneous Authentication of Equals)."),
    ]
    wpa3_fast_roaming_enabled: Annotated[
        bool,
        Field(
            alias="wpa3FastRoamingEnabled",
            description="WPA3 fast roaming can be enabled only if the default fast roaming is enabled",
        ),
    ]


class WifiWpa2Wpa3PersonalSecurityConfigurationOverview(ApiModel):
    """WiFi WPA2 WPA3 personal security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA2_WPA3_PERSONAL"] = "WPA2_WPA3_PERSONAL"


class WifiWpa3EnterpriseSecurityConfigurationDetail(ApiModel):
    """WiFi WPA3 enterprise security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA3_ENTERPRISE"] = "WPA3_ENTERPRISE"
    coa_enabled: Annotated[
        bool, Field(alias="coaEnabled", description="Indicates whether Change of Authorization (COA) is enabled")
    ]
    fast_roaming_enabled: Annotated[
        bool | None,
        Field(
            alias="fastRoamingEnabled",
            description="Fast roaming enabled flag. This feature is not available for IoT configuration.",
        ),
    ] = None
    group_rekey_interval_seconds: Annotated[
        int | None,
        Field(
            alias="groupRekeyIntervalSeconds",
            description="Group rekey interval in seconds. Sets how often connected device groups are assigned a new key. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    radius_configuration: Annotated[WifiEnterpriseRadiusConfiguration, Field(alias="radiusConfiguration")]
    security_mode: Annotated[Literal["DEFAULT", "HIGH_SECURITY_192_BIT"] | str, Field(alias="securityMode")]


class WifiWpa3EnterpriseSecurityConfigurationOverview(ApiModel):
    """WiFi WPA3 enterprise security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA3_ENTERPRISE"] = "WPA3_ENTERPRISE"


class WifiWpa3PersonalSecurityConfigurationDetail(ApiModel):
    """WiFi WPA3 personal security configuration detail"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA3_PERSONAL"] = "WPA3_PERSONAL"
    fast_roaming_enabled: Annotated[
        bool | None,
        Field(
            alias="fastRoamingEnabled",
            description="Fast roaming enabled flag. This feature is not available for IoT configuration.",
        ),
    ] = None
    group_rekey_interval_seconds: Annotated[
        int | None,
        Field(
            alias="groupRekeyIntervalSeconds",
            description="Group rekey interval in seconds. Sets how often connected device groups are assigned a new key. If null, then it is disabled. This feature is not available for IoT configuration.",
        ),
    ] = None
    passphrase: Secret
    radius_configuration: Annotated[WifiNonEnterpriseRadiusConfiguration | None, Field(alias="radiusConfiguration")] = (
        None
    )
    sae_configuration: Annotated[
        WifiSaeConfiguration,
        Field(alias="saeConfiguration", description="Configuration for SAE (Simultaneous Authentication of Equals)."),
    ]


class WifiWpa3PersonalSecurityConfigurationOverview(ApiModel):
    """WiFi WPA3 personal security configuration overview"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["WPA3_PERSONAL"] = "WPA3_PERSONAL"
