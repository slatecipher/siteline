# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `fobs` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.protect.models._common import WirelessConnectionState

__all__ = [
    "Fob",
    "FobArmControlSettings",
    "FobFeatureFlags",
    "FobKeypadSettings",
    "FobPatch",
]


class Fob(ApiModel):
    """Fob"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["fob"], Field(alias="modelKey", description="The model key of the fob")] = "fob"
    arm_control_settings: Annotated[FobArmControlSettings, Field(alias="armControlSettings")]
    away_state: Annotated[
        Literal["ONLINE", "RECENTLY_SEEN", "NO_RECENT_HEARTBEAT", "DEVICE_LOST"] | str,
        Field(alias="awayState", description="Fob presence/away state."),
    ]
    button_labels: Annotated[
        Literal["securityActions", "positionHint"] | str,
        Field(
            alias="buttonLabels", description="Label style applied when this fob is rendered in button selection lists."
        ),
    ]
    feature_flags: Annotated[FobFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of fob")]
    keypad_settings: Annotated[FobKeypadSettings, Field(alias="keypadSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class FobArmControlSettings(ApiModel):
    """Which external arm profiles this fob may arm and disarm, per mode button."""

    arm_profile_id: Annotated[
        str | None,
        Field(
            alias="armProfileId",
            description="External arm profile armed by the Arm button, and disarmed by the Disarm button.",
        ),
    ]
    enabled: Annotated[bool, Field(description="Whether this fob may arm and disarm external arm profiles.")]
    night_profile_id: Annotated[
        str | None,
        Field(
            alias="nightProfileId",
            description="External arm profile armed by the Night button, and disarmed by the Disarm button.",
        ),
    ]


class FobFeatureFlags(ApiModel):
    """Feature flags for the fob."""

    buttons: Annotated[
        list[
            Literal[
                "function",
                "alarmHubButton",
                "arm",
                "disarm",
                "night",
                "panic",
                "left",
                "right",
                "input1",
                "input2",
                "main",
            ]
            | str
        ],
        Field(description="Available button types on the fob."),
    ]
    has_keypad: Annotated[bool, Field(alias="hasKeypad", description="Whether the device has a PIN keypad.")]


class FobKeypadSettings(ApiModel):
    """On-device keypad feedback settings. Only meaningful when featureFlags.hasKeypad."""

    arm_indicator_brightness: Annotated[
        int, Field(alias="armIndicatorBrightness", description="Brightness of the Arm key blink, 1-100%.")
    ]
    arm_indicator_enabled: Annotated[
        bool,
        Field(alias="armIndicatorEnabled", description="Whether the Arm key blinks while its arm profile is armed."),
    ]
    arm_indicator_interval: Annotated[
        int, Field(alias="armIndicatorInterval", description="Seconds between blinks of the Arm key, 1-60.")
    ]
    beep_enabled: Annotated[bool, Field(alias="beepEnabled", description="Whether a keypress beeps.")]
    beep_volume: Annotated[int, Field(alias="beepVolume", description="Keypress beep volume, 0-100%.")]
    night_indicator_brightness: Annotated[
        int, Field(alias="nightIndicatorBrightness", description="Brightness of the Night key blink, 1-100%.")
    ]
    night_indicator_enabled: Annotated[
        bool,
        Field(
            alias="nightIndicatorEnabled", description="Whether the Night key blinks while its arm profile is armed."
        ),
    ]
    night_indicator_interval: Annotated[
        int, Field(alias="nightIndicatorInterval", description="Seconds between blinks of the Night key, 1-60.")
    ]


class FobPatch(ApiModel):
    """Fob patch"""

    name: Annotated[str | None, Field(description="The name of the device.")] = None
