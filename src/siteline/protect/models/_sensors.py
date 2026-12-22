# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `sensors` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.protect.models._common import WirelessConnectionState

__all__ = [
    "AlarmSettings",
    "BatteryStatus",
    "GlassBreakSettings",
    "HumiditySettings",
    "LeakSettings",
    "LightSettings",
    "MotionSettings",
    "Sensor",
    "SensorFeatureFlags",
    "SensorIntegrationFeatureCapability",
    "SensorPatch",
    "SensorStats",
    "SensorStatsHumidity",
    "SensorStatsLight",
    "SensorStatsTemperature",
    "TemperatureSettings",
]


class AlarmSettings(ApiModel):
    """Smoke and carbon monoxide alarm sensor settings."""

    is_enabled: Annotated[
        bool | None, Field(alias="isEnabled", description="Enable smoke and carbon monoxide alarm sensor.")
    ] = None


class BatteryStatus(ApiModel):
    """[DEPRECATED] Use wirelessConnectionState.batteryStatus instead. Battery status."""

    is_low: Annotated[bool | None, Field(alias="isLow", description="Low battery charge level flag.")] = None
    percentage: Annotated[float | None, Field(description="Battery charge level from 0 to 100 (%).")] = None


class GlassBreakSettings(ApiModel):
    """Glass break sensor settings."""

    is_enabled: Annotated[bool | None, Field(alias="isEnabled", description="Enable glass break sensor.")] = None
    sensitivity: Annotated[
        float | None,
        Field(
            description="Glass break sensitivity (0-100) used when system is not armed or when no armed override is set."
        ),
    ] = None
    sensitivity_when_armed: Annotated[
        float | None,
        Field(
            alias="sensitivityWhenArmed",
            description="Glass break sensitivity (0-100) used when the system is armed and `hasCustomSensitivityWhenArmed` is true on the sensor.",
        ),
    ] = None


class HumiditySettings(ApiModel):
    """Relative humidity sensor settings."""

    high_threshold: Annotated[
        float | None, Field(alias="highThreshold", description="Humidity high level threshold from 1 to 99 (%).")
    ] = None
    is_enabled: Annotated[bool | None, Field(alias="isEnabled", description="Enable relative humidity sensor.")] = None
    low_threshold: Annotated[
        float | None, Field(alias="lowThreshold", description="Humidity low level threshold from 1 to 99 (%).")
    ] = None
    margin: Annotated[
        float | None,
        Field(
            description="Humidity threshold detection hysteresis margin (%). Read-only value decided by sensor implementation."
        ),
    ] = None


class LeakSettings(ApiModel):
    """Leak sensor settings."""

    is_external_enabled: Annotated[
        bool | None, Field(alias="isExternalEnabled", description="Enable external water leak detection.")
    ] = None
    is_internal_enabled: Annotated[
        bool | None, Field(alias="isInternalEnabled", description="Enable internal water leak detection.")
    ] = None


class LightSettings(ApiModel):
    """Ambient light sensor settings."""

    high_threshold: Annotated[
        float | None,
        Field(
            alias="highThreshold", description="Ambient light interrupt threshold high level from 1 to 503192 (Lux)."
        ),
    ] = None
    is_enabled: Annotated[bool | None, Field(alias="isEnabled", description="Enable ambient light sensor.")] = None
    low_threshold: Annotated[
        float | None,
        Field(alias="lowThreshold", description="Ambient light interrupt threshold low level from 1 to 503192 (Lux)."),
    ] = None
    margin: Annotated[
        float | None,
        Field(
            description="Ambient light threshold detection hysteresis margin (Lux). Read-only value decided by sensor implementation."
        ),
    ] = None


class MotionSettings(ApiModel):
    """Motion sensor settings."""

    is_enabled: Annotated[bool | None, Field(alias="isEnabled", description="Enable motion sensor.")] = None
    sensitivity: Annotated[
        float | None,
        Field(description="Motion sensitivity (0-100) used when system is not armed or when no armed override is set."),
    ] = None
    sensitivity_when_armed: Annotated[
        float | None,
        Field(
            alias="sensitivityWhenArmed",
            description="Motion sensitivity (0-100) used when the system is armed and `hasCustomSensitivityWhenArmed` is true on the sensor.",
        ),
    ] = None


class Sensor(ApiModel):
    """Sensor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["sensor"], Field(alias="modelKey", description="The model key of the sensor")] = (
        "sensor"
    )
    alarm_settings: Annotated[AlarmSettings, Field(alias="alarmSettings")]
    alarm_triggered_at: Annotated[
        float | None,
        Field(
            alias="alarmTriggeredAt",
            description="Unix timestamp when the smoke or carbon monoxide alarm was triggered, nullable.",
        ),
    ]
    arm_profile_ids: Annotated[
        list[str] | None,
        Field(
            alias="armProfileIds",
            description="When `scheduleMode` is `when_armed`, restricts armed-mode detection to these arm profile ids. Empty or null = all profiles.",
        ),
    ]
    battery_status: Annotated[BatteryStatus, Field(alias="batteryStatus")]
    external_leak_detected_at: Annotated[
        float | None,
        Field(
            alias="externalLeakDetectedAt",
            description="Unix timestamp when the sensor detected an external water leak, nullable.",
        ),
    ]
    feature_flags: Annotated[SensorFeatureFlags | None, Field(alias="featureFlags")] = None
    glass_break_settings: Annotated[GlassBreakSettings, Field(alias="glassBreakSettings")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    has_custom_sensitivity_when_armed: Annotated[
        bool,
        Field(
            alias="hasCustomSensitivityWhenArmed",
            description="When true, glass break and motion both use their respective `sensitivityWhenArmed` value while the system is armed.",
        ),
    ]
    humidity_settings: Annotated[HumiditySettings, Field(alias="humiditySettings")]
    id: Annotated[str, Field(description="The primary key of sensor")]
    is_motion_detected: Annotated[
        bool, Field(alias="isMotionDetected", description="Whether sensor is currently detecting the motion.")
    ]
    is_mounted_incorrectly: Annotated[
        bool | None,
        Field(
            alias="isMountedIncorrectly",
            description="Whether the sensor reports an incorrect mounting orientation (e.g. upside down), null if the sensor doesn't support orientation reporting or hasn't reported yet.",
        ),
    ]
    is_opened: Annotated[bool | None, Field(alias="isOpened", description="Whether the door/window/garage is opened.")]
    leak_detected_at: Annotated[
        float | None,
        Field(alias="leakDetectedAt", description="Unix timestamp when the sensor detected a water leak, nullable."),
    ]
    leak_settings: Annotated[LeakSettings, Field(alias="leakSettings")]
    light_settings: Annotated[LightSettings, Field(alias="lightSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    motion_detected_at: Annotated[
        float | None, Field(alias="motionDetectedAt", description="Unix timestamp when the last motion was detected.")
    ]
    motion_settings: Annotated[MotionSettings, Field(alias="motionSettings")]
    mount_type: Annotated[
        Literal["door", "window", "garage", "leak", "none"] | str,
        Field(alias="mountType", description="Mounting type of the sensor."),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")]
    open_status_changed_at: Annotated[
        float | None,
        Field(
            alias="openStatusChangedAt",
            description="Unix timestamp when the door/window/garage was last opened or closed, nullable.",
        ),
    ]
    schedule_mode: Annotated[
        Literal["always", "when_armed"] | str,
        Field(
            alias="scheduleMode",
            description="When armed-mode detection runs: `always` or only `when_armed`. Applies to both glass break and motion together.",
        ),
    ]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    stats: SensorStats
    tampering_detected_at: Annotated[
        float | None,
        Field(alias="tamperingDetectedAt", description="Unix timestamp when the sensor detected tampering, nullable."),
    ]
    temperature_settings: Annotated[TemperatureSettings, Field(alias="temperatureSettings")]
    type: Annotated[str | None, Field(description="The device model name.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class SensorFeatureFlags(ApiModel):
    """Sensor feature flags."""

    humidity: Annotated[
        SensorIntegrationFeatureCapability | None, Field(description="Matches `stats.humidity` and `humiditySettings`.")
    ] = None
    light: Annotated[
        SensorIntegrationFeatureCapability | None, Field(description="Matches `stats.light` and `lightSettings`.")
    ] = None
    motion: Annotated[
        SensorIntegrationFeatureCapability | None, Field(description="Matches motion state and `motionSettings`.")
    ] = None
    open: Annotated[
        SensorIntegrationFeatureCapability | None,
        Field(description="Matches entry/door-window/garage open state (`isOpened`)."),
    ] = None
    smoke: Annotated[
        SensorIntegrationFeatureCapability | None,
        Field(description="Matches smoke / CO alarm surfaces (`alarmSettings`, `alarmTriggeredAt`)."),
    ] = None
    tamper: Annotated[
        SensorIntegrationFeatureCapability | None,
        Field(description="Matches tamper detection (`tamperingDetectedAt`)."),
    ] = None
    temperature: Annotated[
        SensorIntegrationFeatureCapability | None,
        Field(description="Matches `stats.temperature` and `temperatureSettings`."),
    ] = None
    water_leak: Annotated[
        SensorIntegrationFeatureCapability | None,
        Field(alias="waterLeak", description="Matches leak state and `leakSettings`."),
    ] = None


class SensorIntegrationFeatureCapability(ApiModel):
    """Capability slice for integration responses: how many channels the device provides for one domain (see `channelCount`)."""

    channel_count: Annotated[
        int,
        Field(
            alias="channelCount",
            description="If a capability key is absent (`undefined`), the capability should be treated as not supported. When present, a positive value indicates how many independent channels of that measurement or input the sensor exposes. For example, two temperature probes would report as two channels.",
        ),
    ]


class SensorPatch(ApiModel):
    """Sensor patch"""

    alarm_settings: Annotated[AlarmSettings | None, Field(alias="alarmSettings")] = None
    arm_profile_ids: Annotated[list[str] | None, Field(alias="armProfileIds")] = None
    glass_break_settings: Annotated[GlassBreakSettings | None, Field(alias="glassBreakSettings")] = None
    has_custom_sensitivity_when_armed: Annotated[bool | None, Field(alias="hasCustomSensitivityWhenArmed")] = None
    humidity_settings: Annotated[HumiditySettings | None, Field(alias="humiditySettings")] = None
    light_settings: Annotated[LightSettings | None, Field(alias="lightSettings")] = None
    motion_settings: Annotated[MotionSettings | None, Field(alias="motionSettings")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    schedule_mode: Annotated[Literal["always", "when_armed"] | str | None, Field(alias="scheduleMode")] = None
    temperature_settings: Annotated[TemperatureSettings | None, Field(alias="temperatureSettings")] = None


class SensorStats(ApiModel):
    """Sensor statistics."""

    humidity: Annotated[SensorStatsHumidity | None, Field(description="Relative humidity value (%).")] = None
    light: Annotated[SensorStatsLight | None, Field(description="Ambient light value (Lux).")] = None
    temperature: Annotated[SensorStatsTemperature | None, Field(description="Temperature value (Celsius).")] = None


class SensorStatsHumidity(ApiModel):
    """Relative humidity value (%)."""

    status: Annotated[
        Literal["neutral", "low", "safe", "high", "unknown"] | str | None,
        Field(description="What range does the measured metric fall into"),
    ] = None
    value: Annotated[float | None, Field(description="Decimal value of the metric measured by the sensor")] = None


class SensorStatsLight(ApiModel):
    """Ambient light value (Lux)."""

    status: Annotated[
        Literal["neutral", "low", "safe", "high", "unknown"] | str | None,
        Field(description="What range does the measured metric fall into"),
    ] = None
    value: Annotated[float | None, Field(description="Decimal value of the metric measured by the sensor")] = None


class SensorStatsTemperature(ApiModel):
    """Temperature value (Celsius)."""

    status: Annotated[
        Literal["neutral", "low", "safe", "high", "unknown"] | str | None,
        Field(description="What range does the measured metric fall into"),
    ] = None
    value: Annotated[float | None, Field(description="Decimal value of the metric measured by the sensor")] = None


class TemperatureSettings(ApiModel):
    """Temperature sensor settings."""

    high_threshold: Annotated[
        float | None, Field(alias="highThreshold", description="Temperature high level threshold from -39 to 124 (C).")
    ] = None
    is_enabled: Annotated[bool | None, Field(alias="isEnabled", description="Enable temperature sensor.")] = None
    low_threshold: Annotated[
        float | None, Field(alias="lowThreshold", description="Temperature low level threshold from -39 to 124 (C).")
    ] = None
    margin: Annotated[
        float | None,
        Field(
            description="Temperature threshold detection hysteresis margin (C). Read-only value decided by sensor implementation."
        ),
    ] = None
