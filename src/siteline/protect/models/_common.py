# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models used by more than one area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "AlarmHubStatus",
    "AlarmHubStatusAuxiliaryPowerTerminalStatus",
    "AlarmHubStatusBattery",
    "AlarmHubStatusConnector",
    "AlarmHubStatusConnector12v",
    "AlarmHubStatusConnectorRelay",
    "AlarmHubStatusCover",
    "AlarmHubStatusCurrentMeterChannelStatus",
    "AlarmHubStatusCurrentMeterStatus",
    "AlarmHubStatusEmergencyTerminalStatus",
    "AlarmHubStatusInput",
    "AlarmHubStatusInputPower",
    "AlarmHubStatusInputTerminalStatus",
    "AlarmHubStatusOutput",
    "AlarmHubStatusOutputTerminalStatus",
    "AlarmHubStatusOutputTerminalStatusPins",
    "AlarmHubStatusPoeout",
    "AlarmHubStatusPowerMeter",
    "LinkStation",
    "LinkStationLedSettings",
    "LinkStationThreadNetwork",
    "LinkStationThreadState",
    "LinkStationThreadStateNetwork",
    "SignalState",
    "WirelessBatteryStatus",
    "WirelessConnectionState",
]


class AlarmHubStatus(ApiModel):
    """Alarm hub status and configuration. Only present when isAlarmHub is true."""

    armed: Literal["on", "off"] | str
    auxiliary_power_terminal_status: Annotated[
        dict[str, AlarmHubStatusAuxiliaryPowerTerminalStatus] | None, Field(alias="auxiliaryPowerTerminalStatus")
    ] = None
    battery: AlarmHubStatusBattery | None = None
    buckboost: Literal["on", "off"] | str
    connector: AlarmHubStatusConnector | None = None
    cover: AlarmHubStatusCover | None = None
    current_meter_channel_status: Annotated[
        dict[str, AlarmHubStatusCurrentMeterChannelStatus], Field(alias="currentMeterChannelStatus")
    ]
    current_meter_status: Annotated[dict[str, AlarmHubStatusCurrentMeterStatus], Field(alias="currentMeterStatus")]
    device_tamper_status: Annotated[Literal["tampered", "restored"] | str | None, Field(alias="deviceTamperStatus")] = (
        None
    )
    emergency_terminal_status: Annotated[
        AlarmHubStatusEmergencyTerminalStatus | None, Field(alias="emergencyTerminalStatus")
    ] = None
    input: dict[str, AlarmHubStatusInput]
    input_power: Annotated[AlarmHubStatusInputPower | None, Field(alias="inputPower")] = None
    input_terminal_status: Annotated[
        dict[str, AlarmHubStatusInputTerminalStatus] | None, Field(alias="inputTerminalStatus")
    ] = None
    output: dict[str, AlarmHubStatusOutput]
    output_terminal_status: Annotated[
        dict[str, AlarmHubStatusOutputTerminalStatus] | None, Field(alias="outputTerminalStatus")
    ] = None
    poeout: AlarmHubStatusPoeout | None = None
    power_meter: Annotated[dict[str, AlarmHubStatusPowerMeter], Field(alias="powerMeter")]


class AlarmHubStatusAuxiliaryPowerTerminalStatus(ApiModel):
    """Alarm hub status auxiliary power terminal status"""

    current_ma: Annotated[float | None, Field(alias="currentMa")] = None
    load_percent: Annotated[float | None, Field(alias="loadPercent")] = None
    minus_pin_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str,
        Field(alias="minusPinStatus"),
    ]
    plus_pin_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str,
        Field(alias="plusPinStatus"),
    ]
    status: Literal["not-connected", "partially-connected", "connected"] | str


class AlarmHubStatusBattery(ApiModel):
    """Alarm hub status battery"""

    battery_status: Annotated[Literal["ok", "low", "critical"] | str | None, Field(alias="batteryStatus")] = None
    charging: Literal["on", "off"] | str | None = None
    connection: Literal["connected", "disconnected"] | str | None = None
    voltage: float | None = None


class AlarmHubStatusConnector(ApiModel):
    """Alarm hub status connector"""

    n12v: Annotated[dict[str, AlarmHubStatusConnector12v] | None, Field(alias="12v")] = None
    battery: Literal["connected", "disconnected"] | str | None = None
    emergency: AlarmHubStatusConnector12v | None = None
    poeout: Literal["connected", "disconnected"] | str | None = None
    relay: dict[str, AlarmHubStatusConnectorRelay] | None = None
    tb: dict[str, AlarmHubStatusConnector12v] | None = None


class AlarmHubStatusConnector12v(ApiModel):
    """Alarm hub status connector12v"""

    plus: Annotated[Literal["connected", "disconnected"] | str, Field(alias="+")]
    minus: Annotated[Literal["connected", "disconnected"] | str, Field(alias="-")]


class AlarmHubStatusConnectorRelay(ApiModel):
    """Alarm hub status connector relay"""

    com: Literal["connected", "disconnected"] | str
    nc: Literal["connected", "disconnected"] | str
    no: Literal["connected", "disconnected"] | str


class AlarmHubStatusCover(ApiModel):
    """Alarm hub status cover"""

    distance: int | None = None
    status: Literal["open", "close"] | str | None = None


class AlarmHubStatusCurrentMeterChannelStatus(ApiModel):
    """Alarm hub status current meter channel status"""

    critical_alarm: Annotated[Literal["normal", "alert"] | str, Field(alias="criticalAlarm")]
    critical_threshold: Annotated[float, Field(alias="criticalThreshold")]
    value: float
    warning_alarm: Annotated[Literal["normal", "alert"] | str, Field(alias="warningAlarm")]
    warning_threshold: Annotated[float, Field(alias="warningThreshold")]


class AlarmHubStatusCurrentMeterStatus(ApiModel):
    """Alarm hub status current meter status"""

    critical: Literal["normal", "alert"] | str
    efuse: Literal["normal", "warning", "fault"] | str
    enable: Literal["on", "off"] | str
    power_valid: Annotated[Literal["normal", "alert"] | str, Field(alias="powerValid")]
    timing_control: Annotated[Literal["normal", "alert"] | str, Field(alias="timingControl")]
    warning: Literal["normal", "alert"] | str


class AlarmHubStatusEmergencyTerminalStatus(ApiModel):
    """Alarm hub status emergency terminal status"""

    idle_sub_state: Annotated[Literal["open", "closed"] | str | None, Field(alias="idleSubState")] = None
    minus_pin_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str,
        Field(alias="minusPinStatus"),
    ]
    plus_pin_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str,
        Field(alias="plusPinStatus"),
    ]
    terminal_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short", "partially-connected"]
        | str,
        Field(alias="terminalStatus"),
    ]


class AlarmHubStatusInput(ApiModel):
    """Alarm hub status input"""

    allowed_arming_profiles: Annotated[list[str] | None, Field(alias="allowedArmingProfiles")] = None
    camera_id: Annotated[str | None, Field(alias="cameraId")] = None
    enable: Literal["on", "off"] | str
    eolr: int
    input_type: Annotated[
        Literal["MOTION", "ENTRY", "SMOKE", "GLASS_BREAK", "EMERGENCY_BUTTON"] | str | None, Field(alias="inputType")
    ] = None
    last_triggered_at: Annotated[float | None, Field(alias="lastTriggeredAt")] = None
    name: str | None = None
    power_reset: Annotated[bool | None, Field(alias="powerReset")] = None
    resistor: float
    status: Literal["normal", "alarm", "fault", "short", "cut"] | str
    trigger: int
    trigger_on_current_arming_profile: Annotated[
        Literal["on", "off"] | str | None, Field(alias="triggerOnCurrentArmingProfile")
    ] = None
    trigger_when_disarmed: Annotated[Literal["on", "off"] | str | None, Field(alias="triggerWhenDisarmed")] = None
    type: Literal["no", "nc"] | str


class AlarmHubStatusInputPower(ApiModel):
    """Alarm hub status input power"""

    bt: Literal["low", "high"] | str | None = None
    typ1: Literal["low", "high"] | str | None = None
    typ2: Literal["low", "high"] | str | None = None


class AlarmHubStatusInputTerminalStatus(ApiModel):
    """Alarm hub status input terminal status"""

    idle_sub_state: Annotated[Literal["open", "closed"] | str | None, Field(alias="idleSubState")] = None
    minus_pin_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str,
        Field(alias="minusPinStatus"),
    ]
    plus_pin_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str,
        Field(alias="plusPinStatus"),
    ]
    terminal_status: Annotated[
        Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short", "partially-connected"]
        | str,
        Field(alias="terminalStatus"),
    ]


class AlarmHubStatusOutput(ApiModel):
    """Alarm hub status output"""

    active: Literal["on", "off"] | str
    delay: int | None = None
    duration: int | None = None
    enable: Literal["on", "off"] | str
    name: str | None = None
    status: Literal["wet", "dry"] | str


class AlarmHubStatusOutputTerminalStatus(ApiModel):
    """Alarm hub status output terminal status"""

    efuse_alert: Annotated[Literal["none", "high-current", "over-current"] | str, Field(alias="efuseAlert")]
    mode: Literal["dry-contact", "powered-12v"] | str
    pins: AlarmHubStatusOutputTerminalStatusPins
    status_label: Annotated[Literal["disabled", "off", "active"] | str, Field(alias="statusLabel")]
    wired_pins: Annotated[list[Literal["+", "-", "nc", "no", "com"] | str], Field(alias="wiredPins")]


class AlarmHubStatusOutputTerminalStatusPins(ApiModel):
    """Alarm hub status output terminal status pins"""

    com: Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str
    nc: Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str
    no: Literal["disabled", "idle", "not-connected", "tamper", "triggered", "cut", "short"] | str


class AlarmHubStatusPoeout(ApiModel):
    """Alarm hub status poeout"""

    connection: Literal["connected", "disconnected"] | str | None = None
    power_supply: Annotated[Literal["on", "off"] | str | None, Field(alias="powerSupply")] = None


class AlarmHubStatusPowerMeter(ApiModel):
    """Alarm hub status power meter"""

    alarm: Literal["normal", "alert"] | str
    current: float
    efuse: Literal["normal", "warning", "fault"] | str
    enable: Literal["on", "off"] | str
    power: float
    power_threshold: Annotated[float, Field(alias="powerThreshold")]
    voltage: float


class LinkStation(ApiModel):
    """Link station"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["linkstation"], Field(alias="modelKey", description="The model key of the linkstation")
    ] = "linkstation"
    alarm_hub: Annotated[AlarmHubStatus | None, Field(alias="alarmHub")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of linkStation")]
    is_alarm_hub: Annotated[bool, Field(alias="isAlarmHub", description="Whether the linkstation is an alarm hub.")]
    last_event: Annotated[
        float | None, Field(alias="lastEvent", description="Timestamp when any last event was detected.")
    ]
    led_settings: Annotated[LinkStationLedSettings, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    thread_state: Annotated[LinkStationThreadState, Field(alias="threadState")]
    type: Annotated[str | None, Field(description="The device model name.")]


class LinkStationLedSettings(ApiModel):
    """Status LED settings."""

    is_enabled: Annotated[bool, Field(alias="isEnabled", description="Whether the status LED is enabled.")]


class LinkStationThreadNetwork(ApiModel):
    """Latest Thread network status reported by the gateway."""

    channel: int | None
    error_reason: Annotated[str | None, Field(alias="errorReason")]
    extended_pan_id: Annotated[str | None, Field(alias="extendedPanId")]
    joined_device_count: Annotated[int, Field(alias="joinedDeviceCount")]
    last_updated_at: Annotated[
        float,
        Field(
            alias="lastUpdatedAt",
            description="Wall-clock unix-epoch milliseconds when the gateway last refreshed this status.",
        ),
    ]
    network_name: Annotated[str | None, Field(alias="networkName")]
    pan_id: Annotated[str | None, Field(alias="panId")]
    role: Literal["disabled", "detached", "child", "router", "leader"] | str | None
    status: Literal["ready", "error"] | str


class LinkStationThreadState(ApiModel):
    """Thread mesh runtime state. Populated only on Thread-capable gateway SKUs."""

    network: LinkStationThreadStateNetwork


type LinkStationThreadStateNetwork = LinkStationThreadNetwork | None
"""Link station thread state network: the first of these it matches."""


class SignalState(ApiModel):
    """Signal state."""

    signal_quality: Annotated[
        float | None, Field(alias="signalQuality", description="Percent representation of Bluetooth signal strength.")
    ]
    signal_strength: Annotated[
        float | None, Field(alias="signalStrength", description="dBm value of Bluetooth signal strength.")
    ]


class WirelessBatteryStatus(ApiModel):
    """Battery status."""

    is_low: Annotated[bool, Field(alias="isLow", description="Low battery charge level flag.")]
    percentage: Annotated[float | None, Field(description="Battery charge level from 0 to 100 (%).")]


class WirelessConnectionState(ApiModel):
    """Wireless connection state including signal quality, battery status, and bridge connection."""

    battery_status: Annotated[WirelessBatteryStatus, Field(alias="batteryStatus")]
    bridge: Annotated[str | None, Field(description="The ID of the bridge this device is connected through.")]
    signal_state: Annotated[SignalState, Field(alias="signalState")]
