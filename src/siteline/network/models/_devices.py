# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `devices` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import UserDefinedEntityMetadata

__all__ = [
    "AccessPointFeatureOverview",
    "AdoptedDeviceDetails",
    "AdoptedDeviceOverview",
    "DeviceActionRequest",
    "DeviceAdoptionRequest",
    "DeviceFeatures",
    "DeviceInterfaceStatistics",
    "DevicePhysicalInterfaces",
    "DeviceRestartRequest",
    "DeviceStatistics",
    "DeviceUplinkInterfaceOverview",
    "DeviceUplinkStatistics",
    "LocalLagLocal",
    "OtherDeviceActionRequest",
    "OtherPortActionRequest",
    "PendingDevice",
    "PortActionRequest",
    "PortOverview",
    "PortPoeOverview",
    "PortPoePowerCycleRequest",
    "RadioStatistics",
    "SwitchingFeatureOverview",
    "WirelessRadioOverview",
]


class AccessPointFeatureOverview(ApiModel):
    """Access point feature overview"""

    pass


class AdoptedDeviceDetails(ApiModel):
    """Adopted device details"""

    adopted_at: Annotated[datetime | None, Field(alias="adoptedAt")] = None
    configuration_id: Annotated[str, Field(alias="configurationId")]
    features: DeviceFeatures
    firmware_updatable: Annotated[bool, Field(alias="firmwareUpdatable")]
    firmware_version: Annotated[str | None, Field(alias="firmwareVersion")] = None
    id: UUID
    interfaces: DevicePhysicalInterfaces
    ip_address: Annotated[str, Field(alias="ipAddress")]
    mac_address: Annotated[str, Field(alias="macAddress")]
    model: str
    name: str
    provisioned_at: Annotated[datetime | None, Field(alias="provisionedAt")] = None
    state: (
        Literal[
            "ONLINE",
            "OFFLINE",
            "PENDING_ADOPTION",
            "UPDATING",
            "GETTING_READY",
            "ADOPTING",
            "DELETING",
            "CONNECTION_INTERRUPTED",
            "ISOLATED",
            "U5G_INCORRECT_TOPOLOGY",
        ]
        | str
    )
    supported: bool
    uplink: DeviceUplinkInterfaceOverview | None = None


class AdoptedDeviceOverview(ApiModel):
    """Adopted device overview"""

    features: list[Literal["switching", "accessPoint", "gateway"] | str]
    firmware_updatable: Annotated[bool, Field(alias="firmwareUpdatable")]
    firmware_version: Annotated[str | None, Field(alias="firmwareVersion")] = None
    id: UUID
    interfaces: list[Literal["ports", "radios"] | str]
    ip_address: Annotated[str, Field(alias="ipAddress")]
    mac_address: Annotated[str, Field(alias="macAddress")]
    model: str
    name: str
    state: (
        Literal[
            "ONLINE",
            "OFFLINE",
            "PENDING_ADOPTION",
            "UPDATING",
            "GETTING_READY",
            "ADOPTING",
            "DELETING",
            "CONNECTION_INTERRUPTED",
            "ISOLATED",
            "U5G_INCORRECT_TOPOLOGY",
        ]
        | str
    )
    supported: bool


type DeviceActionRequest = Annotated[
    Annotated[DeviceRestartRequest, Tag("DeviceRestartRequest")]
    | Annotated[OtherDeviceActionRequest, Tag("OtherDeviceActionRequest")],
    Discriminator(tag_of("action", "action", {"RESTART": "DeviceRestartRequest"}, "OtherDeviceActionRequest")),
]
"""Device action request: one of its variants, by `action`; `OtherDeviceActionRequest` for one siteline doesn't know."""


class DeviceAdoptionRequest(ApiModel):
    """Device adoption request"""

    ignore_device_limit: Annotated[bool, Field(alias="ignoreDeviceLimit")]
    mac_address: Annotated[str, Field(alias="macAddress")]


class DeviceFeatures(ApiModel):
    """Device features"""

    access_point: Annotated[AccessPointFeatureOverview | None, Field(alias="accessPoint")] = None
    switching: SwitchingFeatureOverview | None = None


class DeviceInterfaceStatistics(ApiModel):
    """Device interface statistics"""

    radios: list[RadioStatistics] | None = None


class DevicePhysicalInterfaces(ApiModel):
    """Device physical interfaces"""

    ports: list[PortOverview] | None = None
    radios: list[WirelessRadioOverview] | None = None


class DeviceRestartRequest(ApiModel):
    """Device restart request"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["RESTART"] = "RESTART"


class DeviceStatistics(ApiModel):
    """Device statistics"""

    cpu_utilization_pct: Annotated[float | None, Field(alias="cpuUtilizationPct")] = None
    interfaces: DeviceInterfaceStatistics
    last_heartbeat_at: Annotated[datetime | None, Field(alias="lastHeartbeatAt")] = None
    load_average15_min: Annotated[float | None, Field(alias="loadAverage15Min")] = None
    load_average1_min: Annotated[float | None, Field(alias="loadAverage1Min")] = None
    load_average5_min: Annotated[float | None, Field(alias="loadAverage5Min")] = None
    memory_utilization_pct: Annotated[float | None, Field(alias="memoryUtilizationPct")] = None
    next_heartbeat_at: Annotated[datetime | None, Field(alias="nextHeartbeatAt")] = None
    uplink: DeviceUplinkStatistics | None = None
    uptime_sec: Annotated[int | None, Field(alias="uptimeSec")] = None


class DeviceUplinkInterfaceOverview(ApiModel):
    """Uplink interface is device's connection to the parent device in the network topology"""

    device_id: Annotated[UUID, Field(alias="deviceId")]


class DeviceUplinkStatistics(ApiModel):
    """Device uplink statistics"""

    rx_rate_bps: Annotated[int | None, Field(alias="rxRateBps")] = None
    tx_rate_bps: Annotated[int | None, Field(alias="txRateBps")] = None


class LocalLagLocal(ApiModel):
    """Local LAG local"""

    id: UUID
    metadata: UserDefinedEntityMetadata
    port_idxs: Annotated[list[int], Field(alias="portIdxs")]


class OtherDeviceActionRequest(ApiModel):
    """A variant of `DeviceActionRequest` siteline doesn't know yet: its common fields."""

    action: Annotated[str, Field(json_schema_extra={"not": {"enum": ["RESTART"]}})]


class OtherPortActionRequest(ApiModel):
    """A variant of `PortActionRequest` siteline doesn't know yet: its common fields."""

    action: Annotated[str, Field(json_schema_extra={"not": {"enum": ["POWER_CYCLE"]}})]


class PendingDevice(ApiModel):
    """Pending device"""

    adoption_target_site_ids: Annotated[list[UUID], Field(alias="adoptionTargetSiteIds")]
    features: list[Literal["switching", "accessPoint", "gateway"] | str]
    firmware_updatable: Annotated[bool, Field(alias="firmwareUpdatable")]
    firmware_version: Annotated[str | None, Field(alias="firmwareVersion")] = None
    ip_address: Annotated[str, Field(alias="ipAddress")]
    mac_address: Annotated[str, Field(alias="macAddress")]
    model: str
    state: (
        Literal[
            "ONLINE",
            "OFFLINE",
            "PENDING_ADOPTION",
            "UPDATING",
            "GETTING_READY",
            "ADOPTING",
            "DELETING",
            "CONNECTION_INTERRUPTED",
            "ISOLATED",
            "U5G_INCORRECT_TOPOLOGY",
        ]
        | str
    )
    supported: bool


type PortActionRequest = Annotated[
    Annotated[PortPoePowerCycleRequest, Tag("PortPoePowerCycleRequest")]
    | Annotated[OtherPortActionRequest, Tag("OtherPortActionRequest")],
    Discriminator(tag_of("action", "action", {"POWER_CYCLE": "PortPoePowerCycleRequest"}, "OtherPortActionRequest")),
]
"""Port action request: one of its variants, by `action`; `OtherPortActionRequest` for one siteline doesn't know."""


class PortOverview(ApiModel):
    """Port overview"""

    connector: Literal["RJ45", "SFP", "SFPPLUS", "SFP28", "QSFP28"] | str
    idx: int
    max_speed_mbps: Annotated[int, Field(alias="maxSpeedMbps")]
    poe: PortPoeOverview | None = None
    speed_mbps: Annotated[int | None, Field(alias="speedMbps")] = None
    state: Literal["UP", "DOWN", "UNKNOWN"] | str


class PortPoeOverview(ApiModel):
    """Port PoE overview"""

    enabled: Annotated[bool, Field(description="Whether the PoE feature is enabled on the port")]
    standard: Literal["802.3af", "802.3at", "802.3bt"] | str
    state: Annotated[
        Literal["UP", "DOWN", "LIMITED", "UNKNOWN"] | str,
        Field(description="Whether the port currently supplies power to the (connected) device."),
    ]
    type: Annotated[
        Literal[1, 2, 3, 4] | int,
        Field(
            description="The IEEE PoE type the port can supply, which sets its power budget: 1 is 802.3af PoE (up to 15.4 W at the port, 12.95 W at the device, classes 0 to 3), 2 is 802.3at PoE+ (30 W, 25.5 W at the device, class 4), 3 is 802.3bt PoE++ (60 W, 51 W at the device, classes 5 and 6), and 4 is 802.3bt high-power PoE++ (90 W, 71.3 W at the device, classes 7 and 8)."
        ),
    ]


class PortPoePowerCycleRequest(ApiModel):
    """Port PoE power cycle request"""

    _tags: ClassVar[tuple[str, ...]] = ("action",)

    action: Literal["POWER_CYCLE"] = "POWER_CYCLE"


class RadioStatistics(ApiModel):
    """Radio statistics"""

    frequency_ghz: Annotated[float, Field(alias="frequencyGHz")]
    tx_retries_pct: Annotated[float | None, Field(alias="txRetriesPct")] = None


class SwitchingFeatureOverview(ApiModel):
    """Switching feature overview"""

    lags: list[LocalLagLocal]


class WirelessRadioOverview(ApiModel):
    """Wireless radio overview"""

    channel: int | None = None
    channel_width_mhz: Annotated[int, Field(alias="channelWidthMHz")]
    frequency_ghz: Annotated[float, Field(alias="frequencyGHz")]
    tx_power_mode: Annotated[
        Literal["AUTO", "LOW", "MEDIUM", "HIGH", "CUSTOM", "DISABLED"] | str, Field(alias="txPowerMode")
    ]
    wlan_standard: Annotated[
        Literal["802.11a", "802.11b", "802.11g", "802.11n", "802.11ac", "802.11ax", "802.11be", "802.11ah"] | str,
        Field(alias="wlanStandard"),
    ]
