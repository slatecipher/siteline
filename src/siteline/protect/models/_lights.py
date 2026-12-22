# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `lights` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "Light",
    "LightDeviceSettings",
    "LightModeSettings",
    "LightPatch",
]


class Light(ApiModel):
    """Light"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["light"], Field(alias="modelKey", description="The model key of the light")] = "light"
    camera: Annotated[str | None, Field(description="Which camera is configured to be paired to this light.")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of light")]
    is_dark: Annotated[
        bool, Field(alias="isDark", description="Whether the light is currently sensing that it's in a dark scene.")
    ]
    is_light_force_enabled: Annotated[
        bool,
        Field(alias="isLightForceEnabled", description="Whether the light has its main LED currently force-enabled."),
    ]
    is_light_on: Annotated[
        bool, Field(alias="isLightOn", description="Whether the light has its main LED currently enabled.")
    ]
    is_pir_motion_detected: Annotated[
        bool, Field(alias="isPirMotionDetected", description="Whether the light PIR is currently detecting motion")
    ]
    last_motion: Annotated[
        float | None,
        Field(
            alias="lastMotion", description="Unix timestamp of the last time the PIR motion-detection was triggered."
        ),
    ]
    light_device_settings: Annotated[LightDeviceSettings, Field(alias="lightDeviceSettings")]
    light_mode_settings: Annotated[LightModeSettings, Field(alias="lightModeSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class LightDeviceSettings(ApiModel):
    """Hardware settings for light device."""

    is_indicator_enabled: Annotated[
        bool | None, Field(alias="isIndicatorEnabled", description="Turn on/off floodlight status LED indicator.")
    ] = None
    led_level: Annotated[
        float | None, Field(alias="ledLevel", description="Brightness level of the main LED (1-6).")
    ] = None
    pir_duration: Annotated[
        float | None,
        Field(alias="pirDuration", description="How long the light stays on after a motion event in milliseconds."),
    ] = None
    pir_sensitivity: Annotated[
        float | None, Field(alias="pirSensitivity", description="How sensitive is the PIR to motion (0-100)%.")
    ] = None


class LightModeSettings(ApiModel):
    """Settings for when and how your light gets activated"""

    enable_at: Annotated[
        Literal["fulltime", "dark"] | str | None,
        Field(
            alias="enableAt",
            description="At what time is the lighting mode relevant and acted upon (this has no effect when mode is off).",
        ),
    ] = None
    mode: Annotated[
        Literal["always", "motion", "off"] | str | None, Field(description="When will floodlight turn on.")
    ] = None


class LightPatch(ApiModel):
    """Light patch"""

    is_light_force_enabled: Annotated[
        bool | None,
        Field(alias="isLightForceEnabled", description="Whether the light has its main LED currently force-enabled."),
    ] = None
    light_device_settings: Annotated[LightDeviceSettings | None, Field(alias="lightDeviceSettings")] = None
    light_mode_settings: Annotated[LightModeSettings | None, Field(alias="lightModeSettings")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
